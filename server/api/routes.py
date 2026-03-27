from fastapi import FastAPI, HTTPException
from server.models.game import (
    GameStartRequest, GameChoiceRequest, GameCommandRequest, GameResponse, Job
)
from server.game.state import game_state
from server.game.persistence import save_manager
from server.models.game import GameSession
from typing import Optional
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from server.game.story import (
    generate_opening_story_llm, process_choice_llm, process_command_llm, initialize_llm
)

app = FastAPI(title="AI Game API", version="0.1.0")


def _story_for_display(session: GameSession) -> str:
    if session.current_story:
        return session.current_story
    if session.history:
        return session.history[-1]
    return ""



class SaveRequest(BaseModel):
    session_id: str
    save_name: Optional[str] = None

@app.post("/api/llm/init", response_model=dict)
def init_llm():
    try:
        initialize_llm()
        return {"status": "success", "message": "LLM initialized"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/")
def root():
    return {"message": "AI Game API", "version": "0.1.0"}

@app.get("/api/game/saves", response_model=list)
def list_saves_route():
    """List all saved games metadata"""
    return save_manager.list_saves()

@app.get("/api/game/save/{session_id}", response_model=GameResponse)
def load_save_route(session_id: str):
    sess = save_manager.load_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail="Save not found")
    game_state.update_session(sess)
    return GameResponse(
        session_id=sess.session_id,
        username=sess.username,
        story=_story_for_display(sess),
        choices=sess.choices,
        status=sess.status.to_public()
    )

@app.delete("/api/game/save/{session_id}")
def delete_save_route(session_id: str):
    success = save_manager.delete_save(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="No saves found for session_id")
    return {"deleted": True, "session_id": session_id}

@app.post("/api/game/save", response_model=dict)
def explicit_save_route(request: SaveRequest):
    sess = game_state.get_session(request.session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if request.save_name:
        sess.save_name = request.save_name
    path = save_manager.save_session(sess)
    # Persist current state
    game_state.update_session(sess)
    return {"path": path, "session_id": sess.session_id, "save_time": sess.save_time, "save_name": sess.save_name}

@app.post("/api/game/start", response_model=GameResponse)
async def start_game(request: GameStartRequest):
    job = request.job
    session = game_state.create_session(request.username, job)
    story, choices = await generate_opening_story_llm(session)
    session.current_story = story
    session.history = [story]
    session.choices = choices
    game_state.update_session(session)
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status.to_public()
    )

@app.post("/api/game/choice", response_model=GameResponse)
async def make_choice(request: GameChoiceRequest):
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    story, choices = await process_choice_llm(session, request.choice_index)
    session.current_story = story
    session.history.append(story)
    session.choices = choices
    game_state.update_session(session)
    username_in_response = getattr(session, "username", getattr(request, "username", None))
    return GameResponse(
        session_id=session.session_id,
        username=username_in_response,
        story=_story_for_display(session),
        choices=choices,
        status=session.status.to_public()
    )

@app.post("/api/game/command", response_model=GameResponse)
async def send_command(request: GameCommandRequest):
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    story, choices = await process_command_llm(session, request.command)
    session.current_story = story
    session.history.append(story)
    session.choices = choices
    game_state.update_session(session)
    username_in_response = getattr(session, "username", getattr(request, "username", None))
    return GameResponse(
        session_id=session.session_id,
        username=username_in_response,
        story=_story_for_display(session),
        choices=choices,
        status=session.status.to_public()
    )

@app.get("/api/game/status/{session_id}", response_model=GameResponse)
def get_status(session_id: str):
    session = game_state.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    username_in_response = getattr(session, "username", None)
    return GameResponse(
        session_id=session.session_id,
        username=username_in_response,
        story=_story_for_display(session),
        choices=session.choices,
        status=session.status.to_public()
    )
