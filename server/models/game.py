from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum

class Job(str, Enum):
    WARRIOR = "warrior"
    MAGE = "mage"
    PRIEST = "priest"
    SUMMONER = "summoner"
    MECHANIC = "mechanic"
    ORC = "orc"
    NECROMANCER = "necromancer"
    SHADOW_HUNTER = "shadow_hunter"

    @classmethod
    def from_string(cls, value: str) -> "Job":
        try:
            return cls(value.lower())
        except ValueError:
            return cls.WARRIOR

class GameStatus(BaseModel):
    # Core stats visible to gameplay (some are hidden from frontend via API layer)
    hp: int = 100
    max_hp: int = 100
    mp: int = 50
    max_mp: int = 50
    level: int = 1
    job: str = "warrior"
    exp: int = 0
    # Hidden sanity state (not shown to frontend by default)
    sanity: int = 100
    sanity_traits: List[str] = []
    hallucination_events: List[str] = []

    def to_public(self) -> "GameStatusPublic":
        """Return a version of the status suitable for API responses (excluding hidden fields)."""
        return GameStatusPublic(
            hp=self.hp,
            max_hp=self.max_hp,
            mp=self.mp,
            max_mp=self.max_mp,
            level=self.level,
            job=self.job,
            exp=self.exp,
        )

class GameStatusPublic(BaseModel):
    """Public, frontend-safe view of the player's status."""
    hp: int
    max_hp: int
    mp: int
    max_mp: int
    level: int
    job: str
    exp: int

class Relationship(BaseModel):
    name: str
    relation: str = "unknown"
    note: str = ""

class MajorEvent(BaseModel):
    event: str
    turn: int = 0

class MemoryLong(BaseModel):
    relationships: List[Relationship] = []
    major_events: List[MajorEvent] = []
    world_facts: List[str] = []

class GameSession(BaseModel):
    session_id: str
    username: str
    job: Job
    status: GameStatus
    current_story: str = ""
    history: List[str] = []
    choices: List[str] = []
    inventory: List[str] = []
    clue_count: int = 0
    current_node_id: Optional[str] = None
    save_time: Optional[str] = None
    save_name: Optional[str] = None
    turn_count: int = 0
    memory_immediate: List[dict] = []
    memory_scene: str = ""
    memory_long: MemoryLong = Field(default_factory=MemoryLong)

class GameStartRequest(BaseModel):
    username: str
    job: str

class GameActionRequest(BaseModel):
    session_id: str
    command: str

class GameResponse(BaseModel):
    session_id: str
    story: str
    player_action: str = ""
    choices: List[str]
    status: GameStatusPublic
