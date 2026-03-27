from pathlib import Path
from typing import Literal
from pydantic import BaseModel
import json

class Config(BaseModel):
    server_url: str = "http://localhost:8000"
    style: Literal["plain", "rich"] = "rich"
    username: str = ""

class ConfigManager:
    def __init__(self):
        self.config_dir = Path.home() / ".ai-game"
        self.config_file = self.config_dir / "config.json"
    
    def load(self) -> Config:
        if self.config_file.exists():
            data = json.loads(self.config_file.read_text())
            return Config(**data)
        return Config()
    
    def save(self, config: Config):
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(config.model_dump_json(indent=2))
