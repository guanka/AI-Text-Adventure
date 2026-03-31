from fastapi import FastAPI, HTTPException
from server.models.game import (
    GameStartRequest, GameActionRequest, GameResponse, InventoryItem, Skill
)
from server.game.state import game_state
from server.game.persistence import save_manager
from server.models.game import GameSession
from typing import Optional
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from server.game.story import (
    generate_opening_story_llm, process_command_llm, initialize_llm, generate_chapter_outline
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
    return save_manager.list_saves()

@app.get("/api/game/save/{session_id}", response_model=GameResponse)
def load_save_route(session_id: str):
    sess = save_manager.load_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail="Save not found")
    game_state.update_session(sess)
    return GameResponse(
        session_id=sess.session_id,
        story=_story_for_display(sess),
        player_action="",
        choices=sess.choices,
        inventory=[InventoryItem(**i.model_dump()) for i in sess.inventory],
        skills=[Skill(**s.model_dump()) for s in sess.skills],
        status=sess.status.to_public(),
        game_over=getattr(sess.status, 'game_over_reason', None),
        is_victory=getattr(sess.status, 'is_game_over', False) and getattr(sess.status, 'game_over_reason', None) == 'victory',
        is_death=getattr(sess.status, 'is_game_over', False) and getattr(sess.status, 'game_over_reason', None) == 'death',
        is_madness=getattr(sess.status, 'is_game_over', False) and getattr(sess.status, 'game_over_reason', None) == 'madness',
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
    game_state.update_session(sess)
    return {"path": path, "session_id": sess.session_id, "save_time": sess.save_time, "save_name": sess.save_name}

@app.post("/api/game/start", response_model=GameResponse)
async def start_game(request: GameStartRequest):
    job = request.job
    session = game_state.create_session(request.username, job)
    print("start game called.")
    ret = await generate_opening_story_llm(session)
    story = ret[0]
    choices = ret[1]
    session.current_story = story
    session.history = [story]
    session.choices = choices
    game_state.update_session(session)
    return GameResponse(
        session_id=session.session_id,
        story=story,
        player_action="",
        choices=choices,
        inventory=[InventoryItem(**i.model_dump()) for i in session.inventory],
        skills=[Skill(**s.model_dump()) for s in session.skills],
        status=session.status.to_public()
    )

@app.post("/api/game/action", response_model=GameResponse)
async def game_action(request: GameActionRequest):
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    ret = await process_command_llm(session, request.command)
    story = ret[0]
    choices = ret[1]

    session.current_story = story
    session.choices = choices
    game_state.update_session(session)

    return GameResponse(
        session_id=session.session_id,
        story=_story_for_display(session),
        player_action=request.command,
        choices=choices,
        inventory=[InventoryItem(**i.model_dump()) for i in session.inventory],
        skills=[Skill(**s.model_dump()) for s in session.skills],
        status=session.status.to_public(),
        game_over=getattr(session.status, 'game_over_reason', None),
        is_victory=getattr(session.status, 'is_game_over', False) and getattr(session.status, 'game_over_reason', None) == 'victory',
        is_death=getattr(session.status, 'is_game_over', False) and getattr(session.status, 'game_over_reason', None) == 'death',
        is_madness=getattr(session.status, 'is_game_over', False) and getattr(session.status, 'game_over_reason', None) == 'madness',
    )

@app.get("/api/game/status/{session_id}", response_model=GameResponse)
def get_status(session_id: str):
    session = game_state.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return GameResponse(
        session_id=session.session_id,
        story=_story_for_display(session),
        player_action="",
        choices=session.choices,
        inventory=[InventoryItem(**i.model_dump()) for i in session.inventory],
        skills=[Skill(**s.model_dump()) for s in session.skills],
        status=session.status.to_public(),
        game_over=getattr(session.status, 'game_over_reason', None),
        is_victory=getattr(session.status, 'is_game_over', False) and getattr(session.status, 'game_over_reason', None) == 'victory',
        is_death=getattr(session.status, 'is_game_over', False) and getattr(session.status, 'game_over_reason', None) == 'death',
        is_madness=getattr(session.status, 'is_game_over', False) and getattr(session.status, 'game_over_reason', None) == 'madness',
    )
