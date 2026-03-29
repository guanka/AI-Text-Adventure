from typing import Dict, List





CHAPTER_OUTLINE_PROMPT = """你是魔法克苏鲁风格文字冒险游戏的剧情设计师。
请为以下章节设计故事梗概（500字以内），包含：
1. 主要场景和地点
2. 核心冲突或悬念
3. 关键NPC或势力
4. 玩家需要面对的关键选择或挑战
5. 章节结束的标志

只输出故事梗概文本，不要输出其他内容。
"""

def build_game_outline(
    chatper_name: str,
    chapter_desc: str,
) -> List[Dict]:
    return [
        {"role": "user", "content": f"{CHAPTER_OUTLINE_PROMPT} 章节名称：{chatper_name} 描述 {chapter_desc}"}
    ]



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
    "sanity_change": -1
  }
}
"""




def build_action_prompt(
    job: str,
    status: dict,
    chapter_outline: str,
    long_memory_text: str,
    scene_memory_text: str,
    rag_context: str,
    immediate_messages: List[Dict],
    command: str,
) -> List[Dict]:
    messages = []
    messages.append({"role": "system", "content": SYSTEM_PROMPT})
    messages.append({"role": "system", "content": f"玩家职业：{job} 当前状态：  {status.get('sanity_effect')} HP {status.get('hp', 100)}/{status.get('max_hp', 100)}, san {status.get('sanity', 100)}/{status.get('max_sanity', 100)}, 通关进度 n {status.get('chapter_round', 0)}/{status.get('chapter_round_max', 40)}"}),

    if chapter_outline:
        messages.append({"role": "system", "content": f"当前章节剧情大纲：\n{chapter_outline}"})

    if long_memory_text:
        messages.append({"role": "system", "content": long_memory_text})

    if scene_memory_text:
        messages.append({"role": "system", "content": f"当前场景进度：{scene_memory_text}"})

    if rag_context:
        messages.append({"role": "system", "content": f"相关背景知识：\n{rag_context}"})

    messages.extend(immediate_messages)

    messages.append({"role": "user", "content": command})

    return messages
