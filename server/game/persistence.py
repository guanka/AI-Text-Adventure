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
        """Save a GameSession to a JSON file. Returns the file path."""
        self._ensure_dir()
        timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        save_name = session.save_name or ""
        name_parts = [session.session_id, timestamp]
        if save_name:
            name_parts.append(save_name)
        filename = "_".join(name_parts) + ".json"
        path = os.path.join(self.base_dir, filename)

        payload = session.model_dump()
        # Ensure time fields are present
        if not payload.get("save_time"):
            payload["save_time"] = datetime.utcnow().isoformat() + "Z"
        if not payload.get("save_name"):
            payload["save_name"] = session.save_name

        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return path

    def load_session(self, session_id: str) -> Optional[GameSession]:
        """Load the most recent save for a given session_id."""
        self._ensure_dir()
        candidates: List[str] = []
        for fname in os.listdir(self.base_dir):
            if fname.endswith(".json") and fname.startswith(f"{session_id}_"):
                candidates.append(fname)
        if not candidates:
            return None
        # pick newest by file modification time
        candidates.sort(key=lambda x: os.path.getmtime(os.path.join(self.base_dir, x)), reverse=True)
        path = os.path.join(self.base_dir, candidates[0])
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Create GameSession from saved data
            session = GameSession(**data)
            return session
        except Exception:
            return None

    def list_saves(self) -> List[dict]:
        """List metadata for all saves."""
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
                    "chapter": data.get("current_node_id"),
                    "save_name": data.get("save_name"),
                })
            except Exception:
                continue
        # sort by save_time desc if available
        saves.sort(key=lambda x: x.get("save_time") or "", reverse=True)
        return saves

    def delete_save(self, session_id: str) -> bool:
        """Delete all saves for a given session_id. Returns True if any file was deleted."""
        self._ensure_dir()
        deleted = False
        for fname in os.listdir(self.base_dir):
            if fname.startswith(f"{session_id}_") and fname.endswith(".json"):
                try:
                    os.remove(os.path.join(self.base_dir, fname))
                    deleted = True
                except Exception:
                    pass
        return deleted


# Singleton instance for app-wide use
def _get_global_manager() -> SaveGameManager:
    global _GLOBAL_SAVE_MANAGER
    try:
        return _GLOBAL_SAVE_MANAGER  # type: ignore
    except NameError:
        _GLOBAL_SAVE_MANAGER = SaveGameManager()
        return _GLOBAL_SAVE_MANAGER


save_manager = _get_global_manager()
