import re
from typing import Optional, Tuple

BUILTIN_ALIASES = {
    "l": "look",
    "i": "inventory",
    "s": "status",
    "h": "help",
    "q": "quit",
}

def parse_input(user_input: str) -> Tuple[Optional[int], Optional[str]]:
    """
    解析用户输入
    返回 (choice_index, command)
    - choice_index: 数字选项 (1-9)，如果用户输入数字
    - command: 内置命令或用户输入的文本，如果用户输入非数字
    """
    user_input = user_input.strip()
    
    if not user_input:
        return None, None
    
    # 检查是否为数字选项 (1-9)
    if re.match(r'^[1-9]$', user_input):
        return int(user_input), None
    
    # 转换为小写检查命令
    lower_input = user_input.lower()
    
    # 检查内置命令别名
    if lower_input in BUILTIN_ALIASES:
        return None, BUILTIN_ALIASES[lower_input]
    
    # 如果是完整命令名（不是别名），直接返回
    return None, user_input

def is_builtin_command(cmd: str) -> bool:
    """检查是否为内置命令"""
    if not cmd:
        return False
    lower_cmd = cmd.lower()
    return lower_cmd in BUILTIN_ALIASES or lower_cmd in ["look", "inventory", "status", "help", "quit"]

def get_command_description(cmd: str) -> Optional[str]:
    """获取命令描述"""
    descriptions = {
        "look": "查看当前场景",
        "inventory": "查看背包物品",
        "status": "查看角色状态",
        "help": "显示帮助信息",
        "quit": "退出游戏",
    }
    return descriptions.get(cmd.lower())
