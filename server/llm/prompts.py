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

INITIAL_SKILLS_PROMPT = """你是技能设计师。根据玩家职业设计3-4个初始技能。
只使用以下格式输出技能，每行一个技能：
(技能名:消耗NMP冷却M回合)

职业：{job}
输出："""

CHAPTER_REWARD_PROMPT = """你是技能设计师。章节结束，奖励1-2个新技能。
当前已有技能：{current_skills}
只使用以下格式输出技能，每行一个：
(技能名:消耗NMP冷却M回合)

职业：{job}
输出："""

DEATH_NARRATIVE_PROMPT = """你是叙事作家。玩家角色即将死亡（HP ≤ 0）。
请生成一段100字左右的死亡叙事，描述角色最后的场景。
必须严格按以下JSON格式输出，不要输出其他内容：
{{"story": "死亡叙事（100字）", "choices": []}}"""

MADNESS_NARRATIVE_PROMPT = """你是叙事作家。玩家角色即将陷入疯狂（Sanity ≤ 0）。
请生成一段100字左右的疯狂叙事，描述角色精神崩溃的过程。
必须严格按以下JSON格式输出，不要输出其他内容：
{{"story": "疯狂叙事（100字）", "choices": []}}"""

def build_death_narrative_prompt(job: str) -> List[Dict[str, str]]:
    return [
        {"role": "user", "content": DEATH_NARRATIVE_PROMPT.format(job=job)}
    ]

def build_madness_narrative_prompt(job: str) -> List[Dict[str, str]]:
    return [
        {"role": "user", "content": MADNESS_NARRATIVE_PROMPT.format(job=job)}
    ]
def build_game_outline(
    chatper_name: str,
    chapter_desc: str,
) -> List[Dict]:
    return [
        {"role": "user", "content": f"{CHAPTER_OUTLINE_PROMPT} 章节名称：{chatper_name} 描述 {chapter_desc}"}
    ]

def build_initial_skills_prompt(job: str) -> List[Dict[str, str]]:
    return [
        {"role": "user", "content": INITIAL_SKILLS_PROMPT.format(job=job)}
    ]

def build_chapter_reward_prompt(job: str, current_skills: List[str]) -> List[Dict[str, str]]:
    skills_text = ", ".join(current_skills) if current_skills else "无"
    return [
        {"role": "user", "content": CHAPTER_REWARD_PROMPT.format(job=job, current_skills=skills_text)}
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

SYSTEM_PROMPT2 = """你是一台古老的机械打字机，每次敲击只能输出一行JSON。

打字机规则：
- 如果输出包含JSON以外的字符，机器会卡死
- story字段必须包含所有描述，不能额外说话, 最多300个字
- 每次必须提供恰好3个choices
- 物品使用[]标记，技能使用()标记.

示例输出：
{"story":"祠堂大门紧闭，守卫徘徊。你注意到侧墙木窗。","choices":["撬锁潜入","引开守卫","攀爬木窗"],"status_update":{"hp_change":0,"sanity_change":-1}}

现在，打字机开始工作：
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
    inventory: List[Dict] = None,
    skills: List[Dict] = None,
) -> List[Dict]:
    messages = []
    messages.append({"role": "system", "content": SYSTEM_PROMPT2})
    messages.append({"role": "user", "content": f"玩家职业：{job} 当前状态：  {status.get('sanity_effect')} HP {status.get('hp', 100)}/{status.get('max_hp', 100)}, san {status.get('sanity', 100)}/{status.get('max_sanity', 100)}, 通关进度 {status.get('chapter_round', 0)}/{status.get('chapter_round_max', 40)}"})

    # 注入背包（inventory）信息：在状态行之后、剧情大纲之前
    if inventory:
        inv_text = ", ".join(
            f"{it.get('name','')}x{it.get('quantity', 1)}" for it in inventory
        )
        messages.append({"role": "user", "content": f"背包: {inv_text}"})

    # 注入技能信息：在背包信息之后
    if skills:
        skills_text_parts = []
        for s in skills:
            name = s.get('name', '')
            mp = s.get('mp_cost', 0)
            cd = s.get('current_cooldown', 0)
            if cd > 0:
                status = f"{name}({mp}MP,冷却{cd})"
            else:
                status = f"{name}({mp}MP,就绪)"
            skills_text_parts.append(status)
        skills_text = ", ".join(skills_text_parts)
        messages.append({"role": "user", "content": f"技能: {skills_text}"})

    if chapter_outline:
        messages.append({"role": "user", "content": f"当前章节剧情大纲：\n{chapter_outline}"})

    if long_memory_text:
        messages.append({"role": "user", "content": long_memory_text})

    if scene_memory_text:
        messages.append({"role": "user", "content": f"当前场景进度：{scene_memory_text}"})

    if rag_context:
        messages.append({"role": "user", "content": f"相关背景知识：\n{rag_context}"})

    messages.extend(immediate_messages)

    messages.append({"role": "user", "content": command})

    return messages
