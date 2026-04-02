import pytest
from server.game.text_parsers import (
    parse_item_markers,
    parse_skill_markers,
    parse_use_item_command,
    parse_use_skill_command,
)
from server.models.game import Skill


def test_parse_item_markers_with_quantity():
    # New item marker format: inside brackets only, e.g., 【符文碎片x2】
    text = "你发现了【符文碎片x2】"
    assert parse_item_markers(text) == [{"name": "符文碎片", "quantity": 2}]


def test_parse_item_markers_without_quantity():
    # New item marker format: inside brackets only
    text = "你获得了【墓钥匙】"
    assert parse_item_markers(text) == [{"name": "墓钥匙", "quantity": 1}]


def test_parse_item_markers_multiple_markers():
    # Multiple markers with the new format inside brackets
    text = "【符文碎片x2】和【草药x3】"
    assert parse_item_markers(text) == [
        {"name": "符文碎片", "quantity": 2},
        {"name": "草药", "quantity": 3},
    ]


def test_parse_item_markers_empty():
    assert parse_item_markers("") == []


def test_parse_item_markers_no_markers():
    assert parse_item_markers("普通的叙事文本") == []


def test_parse_item_markers_whitespace_tolerance():
    # Whitespace inside the marker should be tolerated
    text = "【 符文碎片 x2 】"
    assert parse_item_markers(text) == [{"name": "符文碎片", "quantity": 2}]


def test_parse_item_markers_malformed_marker():
    # Incomplete marker should not crash and should be ignored
    assert parse_item_markers("【】") == []


def test_parse_skill_markers_full_format():
    # New skill marker format: inside parentheses with name and costs, e.g., (火球术:消耗30MP冷却3回合)
    text = "你学会了(火球术:消耗30MP冷却3回合)"
    assert parse_skill_markers(text) == [
        {"name": "火球术", "mp_cost": 30, "cooldown_rounds": 3}
    ]


def test_parse_skill_markers_minimal_format():
    text = "你学会了(治疗术)"
    assert parse_skill_markers(text) == [{"name": "治疗术", "mp_cost": 0, "cooldown_rounds": 0}]


def test_parse_skill_markers_mp_only():
    text = "(护盾:消耗30 MP)"
    assert parse_skill_markers(text) == [{"name": "护盾", "mp_cost": 30, "cooldown_rounds": 0}]


def test_parse_skill_markers_empty():
    assert parse_skill_markers("") == []


def test_parse_skill_markers_no_markers():
    assert parse_skill_markers("普通叙事") == []


def test_parse_skill_markers_case_variation():
    text = "(火球术:消耗30mp冷却3回合)"
    assert parse_skill_markers(text) == [{"name": "火球术", "mp_cost": 30, "cooldown_rounds": 3}]


def test_parse_use_item_command_basic():
    assert parse_use_item_command("使用符文碎片") == "符文碎片"


def test_parse_use_item_command_alternative_label():
    assert parse_use_item_command("使用物品草药") == "草药"


def test_parse_use_item_command_synonyms():
    assert parse_use_item_command("用药水") == "药水"


def test_parse_use_item_command_non_command():
    assert parse_use_item_command("调查遗迹") is None


def test_parse_use_item_command_empty():
    assert parse_use_item_command("") is None


def test_parse_use_skill_command_matches_full_name():
    skills = [Skill(skill_id="fire", name="火球术", description="火系法术", mp_cost=30, cooldown_rounds=3)]
    assert parse_use_skill_command("使用火球术", skills) == skills[0]


def test_parse_use_skill_command_phrase_match():
    skills = [Skill(skill_id="fire", name="火球术", description="火系法术", mp_cost=30, cooldown_rounds=3)]
    assert parse_use_skill_command("请用火球术攻击", skills) == skills[0]


def test_parse_use_skill_command_no_match():
    skills = [Skill(skill_id="fire", name="火球术", description="火系法术", mp_cost=30, cooldown_rounds=3)]
    assert parse_use_skill_command("调查遗迹", skills) is None


def test_parse_use_skill_command_empty_skills():
    assert parse_use_skill_command("使用火球术", []) is None


def test_parse_skill_markers_raw_llm_output_format():
    text = "消耗5MP冷却0回合\n圣光术:消耗10MP冷却3回合\n治疗祷言:消耗15MP冷却5回合\n神圣护盾:消耗20MP冷却8回合"
    result = parse_skill_markers(text)
    assert result == [
        {"name": "圣光术", "mp_cost": 10, "cooldown_rounds": 3},
        {"name": "治疗祷言", "mp_cost": 15, "cooldown_rounds": 5},
        {"name": "神圣护盾", "mp_cost": 20, "cooldown_rounds": 8},
    ]
