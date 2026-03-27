from pydantic import BaseModel
from typing import Optional, List
from httpx import AsyncClient


class GameStatus(BaseModel):
    hp: int
    max_hp: int
    level: int
    job: str


class GameStartRequest(BaseModel):
    username: str
    job: str


class GameChoiceRequest(BaseModel):
    session_id: str
    choice_index: int


class GameCommandRequest(BaseModel):
    session_id: str
    command: str


class GameResponse(BaseModel):
    session_id: str
    story: str
    choices: List[str]
    status: GameStatus


class GameAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = AsyncClient(base_url=base_url, timeout=60.0)

    async def start_game(self, username: str, job: str) -> GameResponse:
        req = GameStartRequest(username=username, job=job)
        resp = await self.client.post("/api/game/start", json=req.model_dump())
        resp.raise_for_status()
        return GameResponse(**resp.json())

    async def make_choice(self, session_id: str, choice_index: int) -> GameResponse:
        req = GameChoiceRequest(session_id=session_id, choice_index=choice_index)
        resp = await self.client.post("/api/game/choice", json=req.model_dump())
        resp.raise_for_status()
        return GameResponse(**resp.json())

    async def send_command(self, session_id: str, command: str) -> GameResponse:
        req = GameCommandRequest(session_id=session_id, command=command)
        resp = await self.client.post("/api/game/command", json=req.model_dump())
        resp.raise_for_status()
        return GameResponse(**resp.json())

    async def close(self):
        await self.client.aclose()

    async def list_saves(self) -> List[dict]:
        resp = await self.client.get("/api/game/saves")
        resp.raise_for_status()
        return resp.json()

    async def load_save(self, session_id: str) -> dict:
        resp = await self.client.get(f"/api/game/save/{session_id}")
        resp.raise_for_status()
        return resp.json()

    async def save_session(self, session_id: str, save_name: Optional[str] = None) -> dict:
        from pydantic import BaseModel
        class SaveRequest(BaseModel):
            session_id: str
            save_name: Optional[str] = None
        req = SaveRequest(session_id=session_id, save_name=save_name)
        resp = await self.client.post("/api/game/save", json=req.model_dump())
        resp.raise_for_status()
        return resp.json()
