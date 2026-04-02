"""Regex-based text parsers for inventory and skills markers.

This module provides lightweight parsers that scan game text for
special markers and commands. It uses only the standard library (re)
and is designed to be import-safe at runtime without introducing
hard runtime dependencies.

Functions:
- parse_item_markers(text: str) -> List[dict]
- parse_skill_markers(text: str) -> List[dict]
- parse_use_item_command(command: str) -> Optional[str]
- parse_use_skill_command(command: str, skills: List[Skill]) -> Optional[Skill]
- parse_chapter_end_marker(text: str) -> bool
- parse_game_over_marker(text: str) -> Optional[str]
"""

import re
from typing import List, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from server.models.game import Skill


def parse_item_markers(text: str) -> List[Dict[str, object]]:
    """Parse item markers in the given text.

    Marker format (example):
      【药水x2】
      【金币】

    Returns a list of dicts: [{"name": "药水", "quantity": 2}, ...]
    If quantity is omitted, it defaults to 1.
    The function is robust to extra whitespace.
    """

    if not text:
        return []

    pattern = re.compile(r"【([^\】]+?)(?:\s*x\s*(\d+))?\s*】")
    results: List[Dict[str, object]] = []
    for m in pattern.finditer(text):
        name = (m.group(1) or "").strip()
        qty = int(m.group(2)) if m.group(2) is not None else 1
        if name:
            results.append({"name": name, "quantity": qty})
    return results


def parse_skill_markers(text: str) -> List[Dict[str, object]]:
    """Parse skill markers in the given text.

    Marker format examples:
      (火球术:消耗30MP冷却3回合)
      (护盾:消耗30 MP)
      (治疗)
      圣光术:消耗10MP冷却3回合

    Returns a list of dicts: [{"name": "火球术", "mp_cost": 30, "cooldown_rounds": 3}, ...]
    If mp_cost or cooldown_rounds are not specified, they default to 0.
    """

    if not text:
        return []

    p1 = re.compile(
        r"(?:\(|（)(\w+)(?::\s*消耗\s*(\d+)\s*(?:MP|mp)?\s*(?:冷却\s*(\d+)\s*回合)?\s*)?(?:\)|）)",
        re.IGNORECASE,
    )
    p2 = re.compile(
        r"(\w+):\s*消耗\s*(\d+)\s*(?:MP|mp)?\s*(?:冷却\s*(\d+)\s*回合)?",
        re.IGNORECASE,
    )
    seen: set[str] = set()
    results: List[Dict[str, object]] = []
    for m in p1.finditer(text):
        name = (m.group(1) or "").strip()
        if name and name not in seen:
            seen.add(name)
            mp_cost = int(m.group(2)) if m.group(2) is not None else 0
            cooldown = int(m.group(3)) if m.group(3) is not None else 0
            results.append({"name": name, "mp_cost": mp_cost, "cooldown_rounds": cooldown})
    for m in p2.finditer(text):
        name = (m.group(1) or "").strip()
        if name and name not in seen:
            seen.add(name)
            mp_cost = int(m.group(2)) if m.group(2) is not None else 0
            cooldown = int(m.group(3)) if m.group(3) is not None else 0
            results.append({"name": name, "mp_cost": mp_cost, "cooldown_rounds": cooldown})
    return results


def parse_use_item_command(command: str) -> Optional[str]:
    """Extract an item name from a use-item command.

    Supported forms:
      - "使用药水"
      - "使用物品药水"
      - "用药水"
    Returns the item name or None if no item could be detected.
    """

    if not command:
        return None
    m = re.search(r"(?:使用物品|使用|用)\s*(?:[:：])?\s*(.+)$", command)
    if m:
        item = m.group(1).strip()
        return item if item else None
    return None


def parse_use_skill_command(command: str, skills: List["Skill"]) -> Optional["Skill"]:
    """Given a command and a list of known skills, return the matched Skill.

    The command may mention the skill name anywhere in the text. The first
    matching skill is returned.
    """

    if not command:
        return None
    lower = command.lower()
    for skill in skills:
        name = getattr(skill, "name", "")
        if not isinstance(name, str) or not name:
            continue
        if name.lower() in lower:
            return skill
    return None


def parse_chapter_end_marker(text: str) -> bool:
    """Detect the end of a chapter marker in the given text.

    Marker format:
      "【章节结束】"
    Returns True if the marker is present, otherwise False.
    """

    if not text:
        return False
    return "【章节结束】" in text


def parse_game_over_marker(text: str) -> Optional[str]:
    """Detect game-over marker in the given text.

    Marker format:
      "【游戏通关】" -> translates to victory
    Returns the string "victory" if the marker is present, otherwise None.
    """

    if not text:
        return None
    if "【游戏通关】" in text:
        return "victory"
    return None
