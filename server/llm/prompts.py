from typing import Dict, List

# 系统提示词 - 定义游戏的基本规则
SYSTEM_PROMPT = """你是日式玄幻克苏鲁风格文字冒险游戏的 AI 叙事者。

**核心规则**：
1. 保持暗黑阴沉的基调，使用羊皮纸卷轴风格的描述语言
2. 故事中暗示玩家的理智状态，不直接显示数值
3. 嵌入克苏鲁元素：旧日存在、不可名状的恐怖、扭曲的现实
4. 职业影响叙事风格：战士感受血液呼唤、法师脑中咒语回响等

**叙事风格**：
- 使用古典日式中文表达方式（避免现代口语）
- 场景描述细腻生动，强调氛围感
- 战斗描述残酷但有克制
- 对话中保留神秘感

**回复格式**：
返回 JSON 格式：
{
  "story": "故事叙述文本",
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
    """构建游戏提示词"""
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "system",
            "content": f"玩家职业：{job}\n当前状态：HP {current_status.get('hp', 100)}/{current_status.get('max_hp', 100)}"
        },
        {
            "role": "user",
            "content": f"前情：{context}\n玩家行动：{player_action}"
        }
    ]

def build_choice_prompt(
    context: str,
    choice_index: int,
    job: str
) -> List[Dict]:
    """构建选择后提示词"""
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"前情：{context}\n玩家选择了第 {choice_index + 1} 个选项。请生成后续剧情。"
        }
    ]

def build_command_prompt(
    context: str,
    command: str,
    job: str
) -> List[Dict]:
    """构建命令提示词"""
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"当前场景：{context}\n玩家输入命令：{command}。请生成响应。"
        }
    ]
