import json
import os
from server.models.game import GameSession, GameStatus, Job, GameStatusPublic
from server.llm.prompts import build_game_prompt, build_choice_prompt, build_command_prompt
from server.game.sanity import SANITY_TRIGGERS, apply_sanity_damage, generate_sanity_event
from server.llm import LLMFactory, LLMProvider

# LLM 配置
llm_client = None
 
 
LLM_MODEL = LLMFactory.get_default_model()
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
CHAPTER_1_NODES = {
    "start": {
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
    "village_testimonies": {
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
    "investigate_site": {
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
    "night_patrol": {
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
    "entrance_tomb": {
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
    "deep_tomb": {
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
    "chapter_end": {
        "title": "第一章完",
        "description": "你走到血月之巢的尽头，真相在你心中渐渐成形。吸血鬼伯爵只是旧日存在的眷属，而那沉睡的存在正在苏醒...",
        "choices": ["重新开始", "继续探索"],
        "next_nodes": ["start", "start"],
        "effects": [
            {"hp_change": 0, "mp_change": 0, "items": [], "clues": []},
            {"hp_change": 0, "mp_change": 0, "items": [], "clues": []},
        ],
    },
}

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

def _generate_opening_simple(session: GameSession) -> tuple[str, list]:
    job_intro = JOB_INTROS.get(session.job.value, "你是一名冒险者。")
    story = f"{job_intro}\n\n{OPENING_SCENE}"
    session.current_node_id = "start"
    return story, OPENING_CHOICES

def _get_chapter1_node(node_id: str) -> tuple[str, str, list, list[dict]]:
    """获取章节1节点的标题、文本、选项和对应的效果列表。
    返回值：title, story_text, choices, effects_list
    """
    node = CHAPTER_1_NODES.get(node_id)
    if not node:
        return "", "", [], []
    title = node.get("title", "")
    story_text = f"{title}\n\n{node.get('description','')}"
    choices = node.get("choices", [])
    effects = node.get("effects", [])
    return title, story_text, choices, effects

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

def _process_choice_simple(session: GameSession, choice_index: int) -> tuple[str, list]:
    # 使用 Chapter 1 的节点驱动故事进展
    current_node_id = session.current_node_id or "start"
    node = CHAPTER_1_NODES.get(current_node_id)
    if not node:
        return "你迷路在时间的缝隙中。", ["继续"]

    choices = node.get("choices", [])
    if choice_index < 0 or choice_index >= len(choices):
        return f"你犹豫了一下，无法选择。当前节点：{current_node_id}", ["继续"]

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
        next_node = CHAPTER_1_NODES.get(next_node_id, {})
        title = next_node.get("title", "")
        description = next_node.get("description", "")
        story = f"{title}\n\n{description}"
        # 将理智事件文本拼接到故事中（若有）
        if sanity_event_text:
            story += sanity_event_text
        session.current_node_id = next_node_id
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
        session.current_node_id = None
        session.current_story = final_story
        return final_story, []

def _process_command_simple(session: GameSession, command: str) -> tuple[str, list]:
    if command == "look":
        # 如果正在 Chapter 1 节点中，优先从当前节点描述获取观察结果
        if session.current_node_id:
            node = CHAPTER_1_NODES.get(session.current_node_id, {})
            title = node.get("title", "")
            description = node.get("description", "")
            if title or description:
                return f"{title}\n\n{description}", []
        return "你仔细观察周围的环境... 这是一个典型的偏远村落，房屋破旧，但村民们看起来很友善。", []
    elif command == "inventory":
        if session.inventory:
            return f"你的背包里有：{', '.join(session.inventory)}", []
        return "你的背包是空的。", []
    elif command == "status":
        return f"状态：HP {session.status.hp}/{session.status.max_hp}，等级 {session.status.level}，职业 {session.status.job}", []
    else:
        return f"你执行了命令：{command}", []

def initialize_llm(api_key: str = None):
    """初始化 LLM 客户端"""
    global llm_client
    provider = os.getenv("LLM_PROVIDER", "openrouter").lower()
    if provider == LLMProvider.MINIMAX.value:
        from server.llm import MinimaxClient
        llm_client = MinimaxClient(api_key=api_key)
    else:
        from server.llm import OpenRouterClient
        llm_client = OpenRouterClient(api_key=api_key)

async def generate_opening_story_llm(session: GameSession) -> tuple[str, list]:
    """使用 LLM 生成开局故事"""
    global llm_client
    if llm_client is None:
        # 回退到简单版本
        return _generate_opening_simple(session)
    
    try:
        messages = build_game_prompt(
            context=OPENING_SCENE,
            player_action="游戏开始",
            current_status=session.status.model_dump(),
            job=session.job.value
        )
        
        response = await llm_client.chat_completion(
            model=LLM_MODEL,
            messages=messages
        )
        
        content = response["choices"][0]["message"]["content"]
        
        try:
            data = json.loads(content)
            story = data.get("story", content)
            choices = data.get("choices", ["继续"])
            # 检查 story 是否是嵌套的 JSON 字符串，需要二次解析
            if isinstance(story, str):
                try:
                    nested = json.loads(story)
                    story = nested.get("story", story)
                    choices = nested.get("choices", choices)
                except json.JSONDecodeError:
                    pass
            return story, choices
        except json.JSONDecodeError:
            return content, ["继续"]
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        import traceback
        traceback.print_exc()
        if hasattr(e, 'response'):
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
        return _generate_opening_simple(session)

async def process_choice_llm(session: GameSession, choice_index: int) -> tuple[str, list]:
    """使用 LLM 处理选择"""
    global llm_client
    if llm_client is None:
        return _process_choice_simple(session, choice_index)
    
    try:
        messages = build_choice_prompt(
            context=session.current_story,
            choice_index=choice_index,
            job=session.job.value
        )
        
        response = await llm_client.chat_completion(
            model=LLM_MODEL,
            messages=messages
        )
        
        content = response["choices"][0]["message"]["content"]
        
        try:
            data = json.loads(content)
            story = data.get("story", content)
            choices = data.get("choices", ["继续"])
            if isinstance(story, str):
                try:
                    nested = json.loads(story)
                    story = nested.get("story", story)
                    choices = nested.get("choices", choices)
                except json.JSONDecodeError:
                    pass
            status_update = data.get("status_update", {})
            if "hp_change" in status_update:
                session.status.hp += status_update["hp_change"]
            if "sanity_change" in status_update:
                sanity_change = int(status_update["sanity_change"])
                sanity_trigger = status_update.get("sanity_trigger")
                if sanity_trigger:
                    from server.game.sanity import apply_sanity_damage
                    narrative, _ = apply_sanity_damage(session, abs(sanity_change), sanity_trigger)
                    if narrative:
                        story = f"{story}\n\n{narrative}"
                else:
                    session.status.sanity = max(0, int(getattr(session.status, 'sanity', 100)) + int(sanity_change))
            return story, choices
        except json.JSONDecodeError:
            return content, ["继续"]
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        import traceback
        traceback.print_exc()
        if hasattr(e, 'response'):
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
        return _process_choice_simple(session, choice_index)

async def process_command_llm(session: GameSession, command: str) -> tuple[str, list]:
    """使用 LLM 处理命令"""
    global llm_client
    if llm_client is None:
        return _process_command_simple(session, command)
    
    try:
        messages = build_command_prompt(
            context=session.current_story,
            command=command,
            job=session.job.value
        )
        
        response = await llm_client.chat_completion(
            model=LLM_MODEL,
            messages=messages
        )
        
        content = response["choices"][0]["message"]["content"]
        
        try:
            data = json.loads(content)
            story = data.get("story", content)
            choices = data.get("choices", [])
            if isinstance(story, str):
                try:
                    nested = json.loads(story)
                    story = nested.get("story", story)
                    choices = nested.get("choices", choices)
                except json.JSONDecodeError:
                    pass
            return story, choices
        except json.JSONDecodeError:
            return content, []
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        import traceback
        traceback.print_exc()
        if hasattr(e, 'response'):
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
        return f"你执行了命令：{command}", []

__all__ = [
    "generate_opening_story_llm",
    "process_choice_llm",
    "process_command_llm",
    "initialize_llm",
    "_generate_opening_simple",
    "_process_choice_simple",
    "_process_command_simple",
]
