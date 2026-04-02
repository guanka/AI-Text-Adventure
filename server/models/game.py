from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from enum import Enum

class InventoryItem(BaseModel):
    item_id: str = ""
    name: str = ""
    description: str = ""
    item_type: str = "consumable"
    quantity: int = 1

class Skill(BaseModel):
    skill_id: str
    name: str
    description: str
    mp_cost: int
    cooldown_rounds: int
    current_cooldown: int = 0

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
sanity_effect_strs = [
    "终末疯狂",
    "非人共鸣",
    "深渊凝视",
    "人格解离",
    "现实解体",
    "偏执妄想",
    "理性裂痕",
    "神经紧绷",
    "轻微不安",
    "绝对理智",
]
def sanity_effect_cal(sanity: int) -> str:
    if sanity == 100:
        return sanity_effect_strs[len(sanity_effect_strs) - 1]
    idx = int(sanity / 10)
    print(f"Calculating sanity effect for sanity={sanity}, idx={idx}")
    print(f"sanity_effect_strs={len(sanity_effect_strs)}")
    return sanity_effect_strs[idx]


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
    max_sanity: int = 100
    sanity_effect: str = ""
    sanity_traits: List[str] = []
    hallucination_events: List[str] = []
    chapter_round: int = 0
    chapter_round_max: int = 0
    current_chapter: int = 1
    is_game_over: bool = False
    game_over_reason: Optional[str] = None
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
            sanity=self.sanity,
            max_sanity=self.max_sanity,
            sanity_effect=sanity_effect_cal(self.sanity),
            chapter_round=self.chapter_round,
            chapter_round_max=self.chapter_round_max,
            current_chapter=self.current_chapter,
        )

class GameStatusPublic(BaseModel):
    hp: int
    max_hp: int
    mp: int
    max_mp: int
    level: int
    job: str
    exp: int
    sanity: int
    max_sanity: int
    sanity_effect: str = ""
    chapter_round: int = 0
    chapter_round_max: int = 0
    current_chapter: int = 1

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
    chapter_outline: str = ""
    current_chapter: str = ""

    chapter_outlines: List[str] = []
    history: List[str] = []
    choices: List[str] = []
    inventory: List[InventoryItem] = []
    skills: List[Skill] = []
    clue_count: int = 0
    current_node_idx: int = 0
    save_time: Optional[str] = None
    save_name: Optional[str] = None
    turn_count: int = 0
    # 物品冷却：同名物品在拾取/使用后若处于冷却期，不再被加入/重复触发
    item_cooldowns: Dict[str, int] = {}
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
    inventory: List[InventoryItem]
    skills: List[Skill]
    status: GameStatusPublic
    # Game end state and quick flags for the frontend. These are populated
    # by the server using the internal GameStatus fields when available.
    game_over: Optional[str] = None
    is_victory: bool = False
    is_death: bool = False
    is_madness: bool = False
