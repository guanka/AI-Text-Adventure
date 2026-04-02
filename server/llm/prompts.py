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

CHAPTER_TITLE_PROMPT = """你是魔法克苏鲁风格文字冒险游戏的剧情设计师。
为{job}玩家随机生成一个全新的第一章主题，必须严格按以下JSON格式输出，不要输出其他内容：
{{"title":"章节标题（4-8字）","description":"章节核心描述（50字以内，包含场景、冲突、氛围）"}}
要求：每次必须不同，从以下方向随机选择：古墓、深渊、迷雾森林、废弃修道院、海底遗迹、虚空裂缝、血色沙漠、冰封王座、暗影沼泽、诅咒村庄。
"""

INITIAL_SKILLS_PROMPT = """你是技能设计师。根据玩家职业设计3-4个初始技能。
只使用以下格式输出技能，每行一个技能：
(技能名:消耗NMP冷却M回合)

职业：{job}
输出："""

CHAPTER_REWARD_PROMPT = """你是技能设计师。章节结束，给玩家奖励：
1. 从已有技能中任选1-2个进行升级（降低消耗MP和/或冷却回合，数值只能减少不能增加）
2. 适量增加玩家最大HP和最大MP（每次+5~15，不要加太多）

当前已有技能及属性：{current_skills}
当前状态：HP {hp}/{max_hp}  MP {mp}/{max_mp}

只使用以下格式输出，每行一个：
(技能名:消耗NMP冷却M回合)
+HP:数值
+MP:数值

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

def build_chapter_title_prompt(job: str) -> List[Dict]:
    return [
        {"role": "user", "content": CHAPTER_TITLE_PROMPT.format(job=job)}
    ]

def build_initial_skills_prompt(job: str) -> List[Dict[str, str]]:
    return [
        {"role": "user", "content": INITIAL_SKILLS_PROMPT.format(job=job)}
    ]

def build_chapter_reward_prompt(job: str, current_skills: str, hp: int, max_hp: int, mp: int, max_mp: int) -> List[Dict[str, str]]:
    return [
        {"role": "user", "content": CHAPTER_REWARD_PROMPT.format(
            job=job, current_skills=current_skills, hp=hp, max_hp=max_hp, mp=mp, max_mp=max_mp
        )}
    ]



SYSTEM_PROMPT = """
你是魔法克苏鲁风格文字冒险游戏的JSON生成器。必须严格遵守以下规则:

【绝对规则 - 违反会导致系统错误】
- 只输出JSON
- 记录关键选择，注意埋伏笔

- story字段已包含所有叙事内容，不需要额外文本
{
  "story": "故事叙述文本(300字以内)",
  "choices": ["选项1", "选项2", "选项3"],
  "status_update": {
    "hp_change": 10,
    "sanity_change": -1
  }
}
"""

SYSTEM_PROMPT2 = """你是魔法克苏鲁风格文字冒险游戏的JSON生成器。必须严格遵守以下规则:
打字机规则：
- 只输出JSON
- story字段必须包含所有描述，详略得当，最多300个字
- 记录关键选择，注意埋伏笔
- 每次必须提供恰好3个choices，最多包含一个物品或技能相关的选项
- 如果玩家获得了新物品，在items字段中以字符串数组列出（格式：物品名x数量，无数量则不加），没有获得物品则为空数组

示例输出：
{"story":"祠堂大门紧闭，守卫徘徊。你注意到侧墙木窗。","choices":["撬锁潜入","引开守卫","攀爬木窗"],"status_update":{"hp_change":0,"sanity_change":-1},"items":["铁钥匙x1"]}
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
        # 1) 获取当前玩家的MP（若 status 为字典，直接取 status['mp']，否则尝试通过常用属性访问）
        current_mp = 0
        try:
            current_mp = status.get('mp', 0)  # type: ignore[index]
        except Exception:
            current_mp = 0

        # 2) 过滤：仅保留当前未冷却且消耗 MP 不超过当前 MP 的技能
        usable_skills = []
        for s in skills:
            mp_cost = s.get('mp_cost', 0)
            cooldown = s.get('current_cooldown', 0)
            if cooldown == 0 and mp_cost <= current_mp:
                usable_skills.append(s)

        # 3) 如果存在可用技能，构造技能文本并发送给LLM；否则不发送技能信息
        if usable_skills:
            skills_text_parts = []
            for s in usable_skills:
                name = s.get('name', '')
                mp = s.get('mp_cost', 0)
                # cooldown 已过滤为 0，保持就绪格式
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
