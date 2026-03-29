import json
import os
from datetime import datetime
from typing import List, Optional

from server.models.game import GameSession


class SaveGameManager:
    def __init__(self, base_dir: str = "saves"):
        self.base_dir = base_dir
        self._ensure_dir()

    def _ensure_dir(self):
        os.makedirs(self.base_dir, exist_ok=True)

    def save_session(self, session: GameSession) -> str:
        self._ensure_dir()
        filename = f"{session.session_id}.json"
        path = os.path.join(self.base_dir, filename)

        payload = session.model_dump()
        payload["save_time"] = datetime.utcnow().isoformat() + "Z"
        if session.save_name:
            payload["save_name"] = session.save_name

        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return path

    def load_session(self, session_id: str) -> Optional[GameSession]:
        self._ensure_dir()
        path = os.path.join(self.base_dir, f"{session_id}.json")
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            session = GameSession(**data)
            return session
        except Exception:
            return None

    def list_saves(self) -> List[dict]:
        self._ensure_dir()
        saves: List[dict] = []
        for fname in os.listdir(self.base_dir):
            if not fname.endswith(".json"):
                continue
            path = os.path.join(self.base_dir, fname)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                saves.append({
                    "session_id": data.get("session_id"),
                    "username": data.get("username"),
                    "job": data.get("job"),
                    "save_time": data.get("save_time"),
                    "chapter": data.get("current_node_idx", 0),
                    "chapter_round": data.get("chapter_round", 0),
                    "chapter_round_max": data.get("chapter_round_max", 0),
                    "save_name": data.get("save_name"),
                    "_mtime": os.path.getmtime(path),
                })
            except Exception:
                continue
        saves.sort(key=lambda x: x.get("_mtime") or 0, reverse=True)
        for s in saves:
            s.pop("_mtime", None)
        return saves

    def delete_save(self, session_id: str) -> bool:
        self._ensure_dir()
        path = os.path.join(self.base_dir, f"{session_id}.json")
        if os.path.exists(path):
            try:
                os.remove(path)
                return True
            except Exception:
                pass
        return False


# Singleton instance for app-wide use
def _get_global_manager() -> SaveGameManager:
    global _GLOBAL_SAVE_MANAGER
    try:
        return _GLOBAL_SAVE_MANAGER  # type: ignore
    except NameError:
        _GLOBAL_SAVE_MANAGER = SaveGameManager()
        return _GLOBAL_SAVE_MANAGER


save_manager = _get_global_manager()
