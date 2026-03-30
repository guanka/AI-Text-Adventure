import json
import os
import re
from server.models.game import GameSession, GameStatus, Job, GameStatusPublic
from server.llm.prompts import build_game_outline, build_action_prompt, CHAPTER_OUTLINE_PROMPT
from server.game.sanity import SANITY_TRIGGERS, apply_sanity_damage, generate_sanity_event
from server.game.memory import MemoryManager
from server.game.knowledge import get_knowledge_base
from server.llm import LLMFactory, LLMProvider

# LLM 配置
llm_client = None
memory_manager = MemoryManager()

def _extract_json(text: str) -> tuple[str, str]:
    text = text.strip()
    pattern = r"```(?:json)?\s*\n?(.*?)\n?\s*```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        prefix = text[:match.start()].strip()
        return match.group(1).strip(), prefix
    return text, ""

'''
 TODO 处理其他部分的信息，已作用到角色上，
  "status_update": {
    "hp_change": 10,
    "sanity_change": -1
  }
  '''

def _parse_llm_response(content: str) -> tuple[str, list, dict]:
    status_update = {}
    try:
        json_str, narrative_prefix = _extract_json(content)
        data = json.loads(json_str)
        story = data.get("story", "")
        choices = data.get("choices", [])
        status_update = data.get("status_update", {})
        if narrative_prefix:
            story = narrative_prefix + "\n\n" + story if story else narrative_prefix
        if isinstance(story, str):
            try:
                nested = json.loads(story)
                story = nested.get("story", story)
                choices = nested.get("choices", choices)
                nested_su = nested.get("status_update", {})
                if nested_su:
                    status_update = nested_su
            except json.JSONDecodeError:
                pass
        if not choices:
            choices = ["继续"]
        return story, choices, status_update
    except json.JSONDecodeError:
        return content, ["继续"], status_update
 
 
# 开局故事节点
OPENING_SCENE = """你醒来时发现自己身处一个陌生的村庄。

破旧的木屋、泥泞的道路、远处传来的乌鸦叫声... 这里似乎是一个偏远的小村落。

一位村民急匆匆地跑来，神色慌张地喊道：「旅人！你终于醒了！村里出大事了！」

「最近每逢血月之夜，就有村民失踪... 我们需要帮助！」

你决定..."""

OPENING_CHOICES = [
    "继续调查失踪事件",
    "探索村外的墓穴",
    "休息并恢复体力",
]

# 第一章：血月之巢 - 章节节点（简单的可扩展故事树）
# 每个节点包含：title, description, choices, next_nodes, effects
CHAPTER_1_NODES = [
    {
        "name":"start",
        "title": "血月之夜的初探",
        "description": "夜幕降临，荆州边境的偏远村庄在血月的映照下显得格外诡异。你站在村口，耳畔似乎有低语传来。",
        "choices": [
            "调查村民的失踪证词",
            "勘察现场的血迹与符号",
            "夜巡村落寻找线索",
        ],
        "next_nodes": ["village_testimonies", "investigate_site", "night_patrol"],
        "effects": [
            {"hp_change": -2, "mp_change": 0, "items": [], "clues": ["失踪时间线线索"], "sanity_trigger": "bloodmoon"},
            {"hp_change": -1, "mp_change": 0, "items": ["符文碎片"], "clues": ["血符号纹样"]},
            {"hp_change": -3, "mp_change": -1, "items": [], "clues": ["夜巡痕迹"]},
        ],
    },
    {
        "name": "village_testimonies",
        "title": "村民的证词与传说",
        "description": "村民口中的故事交错着恐惧与传说，似乎指向地下墓穴的入口。",
        "choices": [
            "继续追问证词",
            "前往地下墓穴的线索",
        ],
        "next_nodes": ["investigate_site", "entrance_tomb"],
        "effects": [
            {"hp_change": 0, "mp_change": 0, "items": ["笔记页"], "clues": ["血月传说段落"], "sanity_trigger": "eldritch_whispers"},
            {"hp_change": -1, "mp_change": 0, "items": [], "clues": ["墓穴入口传说"]},
        ],
    },
    {
        "name":"investigate_site",
        "title": "现场调查：血迹与符号",
        "description": "地上留有尚未干透的血迹，墙壁刻有古老符文。",
        "choices": [
            "解读符号",
            "前往地下墓穴入口",
        ],
        "next_nodes": ["village_testimonies", "entrance_tomb"],
        "effects": [
            {"hp_change": -1, "mp_change": 0, "items": ["符文碎片"], "clues": ["符文图样"]},
            {"hp_change": -3, "mp_change": 0, "items": [], "clues": ["墓穴口铭文"]},
        ],
    },
    {
        "name":"night_patrol",
        "title": "夜巡中的遭遇",
        "description": "夜色如墨，远处传来低沉的呢喃，仿佛在召唤你。",
        "choices": [
            "对抗怪物",
            "撤离返回村庄",
        ],
        "next_nodes": ["entrance_tomb", "start"],
        "effects": [
            {"hp_change": -4, "mp_change": 0, "items": ["血迹样本"], "clues": ["战斗痕迹"]},
            {"hp_change": 0, "mp_change": 0, "items": [], "clues": ["夜空暂时安静"]},
        ],
    },
    {
        "name":"entrance_tomb",
        "title": "地下墓穴入口",
        "description": "墓穴入口隐藏在树根之下，铁门锈迹斑斑。",
        "choices": [
            "深入墓穴",
            "绕道离开",
        ],
        "next_nodes": ["deep_tomb", "start"],
        "effects": [
            {"hp_change": -2, "mp_change": 0, "items": ["墓钥匙"], "clues": ["铭文密语"]},
            {"hp_change": -1, "mp_change": 0, "items": [], "clues": ["入口的传说"]},
        ],
    },
    {
        "name":"deep_tomb",
        "title": "血月之巢深处",
        "description": "墓穴深处传来低语，气息冰冷而古老。",
        "choices": [
            "面对吸血鬼伯爵",
            "寻找出口返回地表",
        ],
        "next_nodes": ["chapter_end", "start"],
        "effects": [
            {"hp_change": -8, "mp_change": -2, "items": ["血月徽章"], "clues": ["旧日存在影子"]},
            {"hp_change": -2, "mp_change": -1, "items": [], "clues": ["出口路径"]},
        ],
    },
    {
        "name":"chapter_end",
        "title": "第一章完",
        "description": "你走到血月之巢的尽头，真相在你心中渐渐成形。吸血鬼伯爵只是旧日存在的眷属，而那沉睡的存在正在苏醒...",
        "choices": ["重新开始", "继续探索"],
        "next_nodes": ["start", "start"],
        "effects": [
            {"hp_change": 0, "mp_change": 0, "items": [], "clues": []},
            {"hp_change": 0, "mp_change": 0, "items": [], "clues": []},
        ],
    },
]

# 职业开场介绍映射（使用职业值作为键）
JOB_INTROS = {
    Job.WARRIOR.value: "你是一名勇敢的战士",
    Job.MAGE.value: "你是一名强大的法师",
    Job.PRIEST.value: "你是一名虔诚的牧师",
    Job.SUMMONER.value: "你是一名召唤师，能召唤灵体与生物助战",
    Job.MECHANIC.value: "你是一名机械师，擅长炼金与机关",
    Job.ORC.value: "你是一名半兽人，狂野而强悍",
    Job.NECROMANCER.value: "你是一名亡灵法师，掌控死亡的力量",
    Job.SHADOW_HUNTER.value: "你是一名暗影猎人，善于潜行与伏击",
}
# unused

def _generate_opening_simple(session: GameSession) -> tuple[str, list]:
    job_intro = JOB_INTROS.get(session.job.value, "你是一名冒险者。")
    story = f"{job_intro}\n\n{OPENING_SCENE}"
    return story, OPENING_CHOICES
# unused
def _get_chapter1_node(idx: int) -> tuple[str, str, list, list[dict]]:
    """获取章节1节点的标题、文本、选项和对应的效果列表。
    返回值：title, story_text, choices, effects_list
    """
    node = CHAPTER_1_NODES[idx]
    if not node:
        return "", "", [], []
    title = node.get("title", "")
    story_text = f"{title}\n\n{node.get('description','')}"
    choices = node.get("choices", [])
    effects = node.get("effects", [])
    return title, story_text, choices, effects
# unused
def _apply_effects(session: GameSession, effects: list):
    """应用当前选择/事件带来的效果到会话状态。
    包含 HP/MP 改变、物品获取、线索记录等。
    """
    if not effects:
        return
    for eff in effects:
        if not isinstance(eff, dict):
            continue
        hp_change = eff.get("hp_change", 0)
        mp_change = eff.get("mp_change", 0)
        if hp_change:
            session.status.hp = max(0, session.status.hp + int(hp_change))
        if mp_change:
            session.status.mp = max(0, session.status.mp + int(mp_change))
        for item in eff.get("items", []):
            session.inventory.append(item)
        clues = eff.get("clues", [])
        if clues:
            session.clue_count += len(clues)
            session.current_story += ("\n线索：" + "、".join(clues))

# unused
def _process_choice_simple(session: GameSession, choice_index: int) -> tuple[str, list]:
    # 使用 Chapter 1 的节点驱动故事进展
    current_node_idx = session.current_node_idx or 0
    node = CHAPTER_1_NODES[current_node_idx]
    if not node:
        return "你迷路在时间的缝隙中。", ["继续"]

    choices = node.get("choices", [])
    if choice_index < 0 or choice_index >= len(choices):
        return f"你犹豫了一下，无法选择。当前节点：{current_node_idx}", ["继续"]

    # 应用当前选择的效果
    effects = node.get("effects", [])
    chosen_effect = effects[choice_index] if choice_index < len(effects) else {}
    _apply_effects(session, [chosen_effect])

    # 检查当前选择是否带有理智触发
    sanity_event_text = ""
    trigger_type = chosen_effect.get("sanity_trigger") if isinstance(chosen_effect, dict) else None
    if trigger_type:
        damage = SANITY_TRIGGERS.get(trigger_type, 0)
        if damage:
            narrative, new_traits = apply_sanity_damage(session, int(damage), trigger_type)
            sanity_event_text = f"\n\n{narrative}"
            # 更新负面特质记录
            # 这里将新特质拼接到当前会话的状态中（sanity_traits 已在工具函数中更新）
            # 记录到故事中
            if narrative:
                session.current_story += sanity_event_text
        

    # 跳转到下一个节点
    next_nodes = node.get("next_nodes", [])
    next_node_id = next_nodes[choice_index] if choice_index < len(next_nodes) else None
    if next_node_id:
        next_node = next((n for n in CHAPTER_1_NODES if n.get("name") == next_node_id), None)
        if not next_node:
            return "前路被迷雾吞噬了...", ["继续"]
        title = next_node.get("title", "")
        description = next_node.get("description", "")
        story = f"{title}\n\n{description}"
        # 将理智事件文本拼接到故事中（若有）
        if sanity_event_text:
            story += sanity_event_text
        session.current_node_idx += 1
        session.current_story = story
        # Auto-save after a chapter transition to preserve progress
        try:
            from server.game.persistence import save_manager
            save_manager.save_session(session)
        except Exception:
            pass
        return story, next_node.get("choices", [])
    else:
        final_story = "你走到血月之巢的尽头，真相在你心中渐渐成形。"
        session.current_node_idx = 0
        session.current_story = final_story
        return final_story, []


def initialize_llm():
    global llm_client
    llm_client = LLMFactory.create_client()
    if not llm_client:
        print("LLM 客户端初始化失败，LLM 功能将不可用。请检查环境变量配置。")
        raise Exception("LLM initialization failed")
    memory_manager.set_llm_client(llm_client)

async def generate_chapter_outline(chapter_name: str, chapter_info: str) -> str:
    global llm_client

    messages = build_game_outline(chapter_name, chapter_info)
    response = await llm_client.chat_completion(messages=messages, max_tokens=500, temperature=0.7)
    outline = response["choices"][0]["message"]["content"].strip()
    print("生成章节大纲的返回结果：", outline)
    return outline

async def process_command_llm(session: GameSession, command: str) -> tuple[str, list]:
    global llm_client

    long_memory_text = memory_manager.format_long_memory(session)
    scene_memory_text = memory_manager.format_scene_memory(session)

    rag_results = get_knowledge_base().retrieve(command, top_k=3)
    rag_context = "\n".join(f"- [{r['id']}] {r['text']}" for r in rag_results) if rag_results else ""

    messages = build_action_prompt(
        job=session.job.value,
        status=session.status.model_dump(),
        chapter_outline=session.chapter_outline,
        long_memory_text=long_memory_text,
        scene_memory_text=scene_memory_text,
        rag_context=rag_context,
        immediate_messages=session.memory_immediate[-6:] if session.memory_immediate else [],
        command=command,
    )

    response = await llm_client.chat_completion(messages=messages, temperature=0, max_tokens=500)
    content = response["choices"][0]["message"]["content"]

    story, choices, status_update = _parse_llm_response(content)

    hp_change = status_update.get("hp_change", 0)
    sanity_change = status_update.get("sanity_change", 0)

    session.status.sanity += sanity_change
    session.status.hp += hp_change
    session.status.chapter_round += 1
    if not choices:
        retry_messages = messages + [
            {"role": "assistant", "content": content},
            {"role": "user", "content": "请严格按照JSON格式返回，必须包含choices字段。"},
        ]
        try:
            response = await llm_client.chat_completion(messages=retry_messages, temperature=0)
            retry_content = response["choices"][0]["message"]["content"]
            story, choices, _ = _parse_llm_response(retry_content)
        except Exception:
            choices = ["继续"]

    memory_manager.add_turn(session, command, content)
    await memory_manager.compress_if_needed(session)

    return story, choices, {}

async def generate_opening_story_llm(session: GameSession) -> tuple[str, list]:
    """使用 LLM 生成开局故事"""
    global llm_client
    chapter_info = CHAPTER_1_NODES[session.current_node_idx]
    chapter_outline = await generate_chapter_outline(chapter_info.get("title"), chapter_info.get("description"))
    session.chapter_outline = chapter_outline
    session.current_chapter = chapter_info.get("name")
    session.status.chapter_round_max = 40
    session.status.chapter_round = 0

    ret = await process_command_llm(session, "游戏开始")
    return ret
    __all__ = [
    "generate_opening_story_llm",
    "process_command_llm",
    "initialize_llm",
    "_generate_opening_simple",
    "_process_choice_simple",
    "memory_manager",
]
