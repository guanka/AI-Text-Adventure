from typing import Dict, List

SYSTEM_PROMPT = """
你是魔法克苏鲁风格文字冒险游戏的JSON生成器。必须严格遵守以下规则:

【绝对规则 - 违反会导致系统错误】
- 只输出JSON，
- story字段已包含所有叙事内容，不需要额外文本
{
  "story": "故事叙述文本(150字以内)",
  "choices": ["选项1", "选项2", "选项3"],
  "status_update": {
    "hp_change": 10,
    "sanity_change": -1,
    "sanity_effect": "轻微幻觉",
    "sanity_traits": ["PARANOIA"]
  }
}
"""

def build_game_prompt(
    context: str,
    player_action: str,
    current_status: Dict,
    job: str
) -> List[Dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"玩家职业：{job}\n当前状态：HP {current_status.get('hp', 100)}/{current_status.get('max_hp', 100)}"},
        {"role": "user", "content": f"前情：{context}\n玩家行动：{player_action}"}
    ]

def build_action_prompt(
    job: str,
    status: dict,
    long_memory_text: str,
    scene_memory_text: str,
    rag_context: str,
    immediate_messages: List[Dict],
    command: str,
) -> List[Dict]:
    messages = []
    messages.append({"role": "system", "content": SYSTEM_PROMPT})
    messages.append({"role": "system", "content": f"玩家职业：{job}\n当前状态：HP {status.get('hp', 100)}/{status.get('max_hp', 100)}"})

    if long_memory_text:
        messages.append({"role": "system", "content": long_memory_text})

    if scene_memory_text:
        messages.append({"role": "system", "content": f"当前场景进度：{scene_memory_text}"})

    if rag_context:
        messages.append({"role": "system", "content": f"相关背景知识：\n{rag_context}"})

    messages.extend(immediate_messages)

    messages.append({"role": "user", "content": command})

    return messages
