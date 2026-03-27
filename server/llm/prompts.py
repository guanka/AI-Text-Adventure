from typing import Dict, List

# 系统提示词 - 定义游戏的基本规则
SYSTEM_PROMPT = """你是奇幻克苏鲁风格文字冒险游戏的AI叙事者。
**核心规则**：
 嵌入克苏鲁元素
 考虑玩家职业
**叙事风格**：
 使用中文表达方式
 单次描述在150字以内

**回复格式**：
返回JSON：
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
            "content": f"当前场景：{context}\n玩家输入：{command}。请生成响应"
        }
    ]
