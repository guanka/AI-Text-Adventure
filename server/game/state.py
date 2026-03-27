import uuid
from typing import Dict, Optional
from server.models.game import GameSession, Job, GameStatus
from server.game.persistence import save_manager


class GameStateManager:
    def __init__(self):
        self._sessions: Dict[str, GameSession] = {}
    
    def create_session(self, username: str, job: str) -> GameSession:
        session_id = str(uuid.uuid4())[:8]
        job_enum = Job.from_string(job)
        status = GameStatus(job=job_enum.value)
        session = GameSession(
            session_id=session_id,
            username=username,
            job=job_enum,
            status=status
        )
        self._sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[GameSession]:
        return self._sessions.get(session_id)
    
    def update_session(self, session: GameSession):
        self._sessions[session.session_id] = session
        # Auto-save on any session update to preserve progress
        try:
            save_manager.save_session(session)
        except Exception:
            # Do not block game flow if persistence fails
            pass
    
    def delete_session(self, session_id: str):
        if session_id in self._sessions:
            del self._sessions[session_id]

game_state = GameStateManager()
