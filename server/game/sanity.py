from typing import List, Tuple
from server.models.game import GameSession

# unused
# Trait constants
PARANOIA = "PARANOIA"
HALLUCINATION_VISUAL = "HALLUCINATION_VISUAL"
HALLUCINATION_AUDITORY = "HALLUCINATION_AUDITORY"
TIME_DISTORTION = "TIME_DISTORTION"
MEMORY_LOSS = "MEMORY_LOSS"
COMMUNICATION_DISORDER = "COMMUNICATION_DISORDER"

# Simple mapping of encounter type to sanity damage
SANITY_TRIGGERS = {
    # common eldritch encounters
    "bloodmoon": 2,
    "eldritch_whispers": 3,
    "abyssal_presence": 4,
    "tomb_resonance": 5,
}

def generate_sanity_event(session: GameSession, trigger_type: str) -> str:
    """Return a narrative describing mental strain from a sanity trigger."""
    name = getattr(session.job, "value", str(session.job))
    # Simple deterministic flavor text based on trigger
    if trigger_type == "bloodmoon":
        return "你感到一阵冷意袭上心头，现实像血月的光影般扭曲，眩目的幻象在眼前浮现。"
    if trigger_type == "eldritch_whispers":
        return "耳畔传来不可名状的低语，仿佛来自深渊深处，令你难以分辨是真是假。"
    if trigger_type == "abyssal_presence":
        return "黑暗深处似乎有触手在搅动你的记忆，时间的线索一寸寸崩塌。"
    if trigger_type == "tomb_resonance":
        return "墓穴的回声在脑海中回荡，记忆仿佛被封存的锁链拉紧。"
    return "你感觉脑海被某种难以名状的力量所触碰，理智在摇晃。"

def apply_sanity_damage(session: GameSession, damage: int, trigger_type: str) -> Tuple[str, List[str]]:
    """Apply sanity damage and accumulate negative traits.
    Returns (narrative_description, new_traits_added).
    """
    narrative = generate_sanity_event(session, trigger_type) if damage else generate_sanity_event(session, trigger_type)
    # Deduct sanity
    current = getattr(session.status, "sanity", 100)
    new_sanity = max(0, int(current) - int(damage))
    session.status.sanity = new_sanity

    # Decide which traits to add deterministically based on damage
    new_traits: List[str] = []
    if damage >= 5:
        new_traits.append(PARANOIA)
    if damage >= 4:
        new_traits.append(HALLUCINATION_VISUAL)
    elif damage >= 3:
        new_traits.append(HALLUCINATION_AUDITORY)
    elif damage >= 2:
        new_traits.append(TIME_DISTORTION)
    elif damage >= 1:
        new_traits.append(MEMORY_LOSS)

    # Merge traits into session history (avoid duplicates)
    existing = set(session.status.sanity_traits or [])
    for t in new_traits:
        if t not in existing:
            session.status.sanity_traits.append(t)
            existing.add(t)

    narrative_with_traits = narrative
    if new_traits:
        narrative_with_traits += f" 负面特质增加：{', '.join(new_traits)}。"

    # Record the hallucination narrative as part of global events
    if not hasattr(session.status, "hallucination_events"):
        session.status.hallucination_events = []  # type: ignore[attr-defined]
    session.status.hallucination_events.append(narrative_with_traits)

    return narrative_with_traits, new_traits
