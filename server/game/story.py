import json
import os
import re
from server.models.game import GameSession, InventoryItem, Skill
from server.llm.prompts import (
    build_game_outline,
    build_action_prompt,
    build_initial_skills_prompt,
    build_chapter_reward_prompt,
    build_chapter_title_prompt,
)
from server.game.text_parsers import (
    parse_item_markers,
    parse_skill_markers,
    parse_chapter_end_marker,
    parse_use_skill_command,
    parse_use_item_command,
)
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

def _parse_llm_response(content: str) -> tuple[str, list, dict, list]:
    status_update = {}
    items = []
    try:
        json_str, narrative_prefix = _extract_json(content)
        data = json.loads(json_str)
        story = data.get("story", "")
        choices = data.get("choices", [])
        status_update = data.get("status_update", {})
        items = data.get("items", [])
        if not isinstance(items, list):
            items = []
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
        return story, choices, status_update, items
    except json.JSONDecodeError:
        return content, ["继续"], status_update, items

# Death/Madness narrative generators
async def _generate_death_narrative(session: "GameSession") -> str:
    # HP <= 0: generate death narrative via LLM prompt.
    from server.llm.prompts import build_death_narrative_prompt
    global llm_client
    messages = build_death_narrative_prompt(session.job.value)
    try:
        response = await llm_client.chat_completion(messages=messages, max_tokens=300, temperature=0.7)
        content = response["choices"][0]["message"]["content"]
        result = _extract_json(content)
        if result:
            return result.get("story", "你已死亡。")
    except Exception:
        pass
    return "你已死亡，故事在此终结。"

async def _generate_madness_narrative(session: "GameSession") -> str:
    # Sanity <= 0: generate madness narrative via LLM prompt.
    from server.llm.prompts import build_madness_narrative_prompt
    global llm_client
    messages = build_madness_narrative_prompt(session.job.value)
    try:
        response = await llm_client.chat_completion(messages=messages, max_tokens=300, temperature=0.7)
        content = response["choices"][0]["message"]["content"]
        result = _extract_json(content)
        if result:
            return result.get("story", "你已陷入疯狂。")
    except Exception:
        pass
    return "你已陷入疯狂，故事在此终结。"


# Inventory helper: add item with stacking
def _add_item_to_inventory(session: GameSession, item_data: dict):
    name = item_data.get("name", "")
    qty = int(item_data.get("quantity", 1))
    if not name:
        return
    # find existing
    for inv in session.inventory:
        if inv.name == name:
            inv.quantity += max(0, qty)
            return
    # create new
    new_item = InventoryItem(
        item_id=name.lower().replace(" ", "_"),
        name=name,
        description="",
        item_type="consumable",
        quantity=qty,
    )
    session.inventory.append(new_item)

# 开局故事节点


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


async def generate_initial_skills(session: GameSession):
    from server.llm.prompts import build_initial_skills_prompt
    messages = build_initial_skills_prompt(session.job.value)
    try:
        response = await llm_client.chat_completion(messages=messages, max_tokens=500, temperature=0.7)
        content = response["choices"][0]["message"]["content"]
        skill_dicts = parse_skill_markers(content)
        for sd in skill_dicts:
            name = sd.get("name", "").strip()
            if not name:
                continue
            if not any(s.name == name for s in session.skills):
                skill = Skill(
                    skill_id=name.lower().replace(" ", "_"),
                    name=name,
                    description="",
                    mp_cost=int(sd.get("mp_cost", 0)),
                    cooldown_rounds=int(sd.get("cooldown_rounds", 0)),
                    current_cooldown=0,
                )
                session.skills.append(skill)
    except Exception:
        pass


async def generate_chapter_reward(session: GameSession):
    from server.llm.prompts import build_chapter_reward_prompt
    current_skill_names = [s.name for s in session.skills]
    skills_text = ", ".join(
        f"{s.name}({s.mp_cost}MP,冷却{s.cooldown_rounds}回合)" for s in session.skills
    )
    messages = build_chapter_reward_prompt(
        session.job.value, skills_text,
        session.status.hp, session.status.max_hp,
        session.status.mp, session.status.max_mp,
    )
    try:
        response = await llm_client.chat_completion(messages=messages, max_tokens=200, temperature=0.7)
        content = response["choices"][0]["message"]["content"]
        for sd in parse_skill_markers(content):
            name = sd.get("name", "").strip()
            if not name:
                continue
            for s in session.skills:
                if s.name == name:
                    new_mp = int(sd.get("mp_cost", s.mp_cost))
                    new_cd = int(sd.get("cooldown_rounds", s.cooldown_rounds))
                    if new_mp < s.mp_cost:
                        s.mp_cost = new_mp
                    if new_cd < s.cooldown_rounds:
                        s.cooldown_rounds = new_cd
                    break
        import re
        for m in re.finditer(r"\+HP\s*[:：]\s*(\d+)", content):
            val = int(m.group(1))
            session.status.max_hp += val
            session.status.hp += val
        for m in re.finditer(r"\+MP\s*[:：]\s*(\d+)", content):
            val = int(m.group(1))
            session.status.max_mp += val
            session.status.mp += val
    except Exception:
        pass

async def process_command_llm(session: GameSession, command: str) -> tuple[str, list, dict]:
    global llm_client

    long_memory_text = memory_manager.format_long_memory(session)
    scene_memory_text = memory_manager.format_scene_memory(session)

    rag_results = get_knowledge_base().retrieve(command, top_k=3)
    rag_context = "\n".join(f"- [{r['id']}] {r['text']}" for r in rag_results) if rag_results else ""

    # Pre-handle skill usage in the command before sending to LLM
    skill_use = parse_use_skill_command(command, getattr(session, 'skills', []))
    if skill_use:
        if getattr(skill_use, 'current_cooldown', 0) == 0:
            mp_cost = getattr(skill_use, 'mp_cost', 0)
            if getattr(session.status, 'mp', 0) >= mp_cost:
                session.status.mp = max(0, session.status.mp - int(mp_cost))
                skill_use.current_cooldown = getattr(skill_use, 'cooldown_rounds', 0)
                command = f"使用{getattr(skill_use, 'name', '')}"
            else:
                return (f"MP不足，无法使用{getattr(skill_use, 'name', '')}", ["继续"], {})
        else:
            return (f"{getattr(skill_use, 'name', '')}还在冷却中（剩余{getattr(skill_use, 'current_cooldown', 0)}回合）", ["继续"], {})
    # 使用物品并设置冷却（替代此前的 consumed_item_name 方案）
    item_name = parse_use_item_command(command)
    if item_name:
        inv_match = None
        for it in session.inventory:
            if it.name == item_name:
                inv_match = it
                break
        if inv_match:
            # 设定物品使用后的 cooldown（3 回合）
            session.item_cooldowns[inv_match.name] = 3
            inv_match.quantity = max(0, inv_match.quantity - 1)
            command = f"使用{inv_match.name}"
            if inv_match.quantity <= 0:
                session.inventory = [ii for ii in session.inventory if ii.quantity > 0]

    messages = build_action_prompt(
        job=session.job.value,
        status=session.status.model_dump(),
        chapter_outline=session.chapter_outline,
        long_memory_text=long_memory_text,
        scene_memory_text=scene_memory_text,
        rag_context=rag_context,
        immediate_messages=session.memory_immediate[-6:] if session.memory_immediate else [],
        command=command,
        inventory=[i.model_dump() for i in session.inventory],
        skills=[s.model_dump() for s in session.skills],
    )

    response = await llm_client.chat_completion(messages=messages, temperature=0, max_tokens=1000)
    content = response["choices"][0]["message"]["content"]

    story, choices, status_update, new_items = _parse_llm_response(content)

    hp_change = status_update.get("hp_change", 0)
    sanity_change = status_update.get("sanity_change", 0)

    session.status.sanity += sanity_change
    session.status.hp += hp_change
    if session.status.hp < 0:
        print("警告：HP 变为负数，游戏即将结束。 ")
    if session.status.sanity < 0:
        print("警告：理智值变为负数，可能会触发特殊结局或游戏结束。")
    
    session.status.chapter_round += 1
    # 每回合开始时处理物品冷却
    for item_name in list(getattr(session, 'item_cooldowns', {}).keys()):
        session.item_cooldowns[item_name] -= 1
        if session.item_cooldowns[item_name] <= 0:
            del session.item_cooldowns[item_name]
    # 解析 LLM 返回中的物品/技能标记并更新背包与技能表
    try:
        for raw in new_items:
            if isinstance(raw, str):
                m = re.match(r"(.+?)\s*[xX×]\s*(\d+)", raw.strip())
                if m:
                    item_dict = {"name": m.group(1).strip(), "quantity": int(m.group(2))}
                else:
                    item_dict = {"name": raw.strip(), "quantity": 1}
            elif isinstance(raw, dict):
                item_dict = raw
            else:
                continue
            name = item_dict.get("name", "").strip()
            if not name or name in session.item_cooldowns:
                continue
            _add_item_to_inventory(session, item_dict)
            session.item_cooldowns[name] = 3
        new_skills = parse_skill_markers(content)
        for sd in new_skills:
            name = sd.get("name", "").strip()
            if not name:
                continue
            if not any(s.name == name for s in session.skills):
                skill = Skill(
                    skill_id=name.lower().replace(" ", "_"),
                    name=name,
                    description="",
                    mp_cost=int(sd.get("mp_cost", 0)),
                    cooldown_rounds=int(sd.get("cooldown_rounds", 0)),
                    current_cooldown=0,
                )
                session.skills.append(skill)
    except Exception:
        pass
    # 技能冷却递减
    for s in getattr(session, 'skills', []):
        if getattr(s, 'current_cooldown', 0) > 0:
            s.current_cooldown = max(0, s.current_cooldown - 1)
    # 章节奖励触发检查
    if getattr(session, 'turn_count', 0) >= getattr(session.status, 'chapter_round_max', 0):
        await generate_chapter_reward(session)
    if not choices:
        retry_messages = messages + [
            {"role": "assistant", "content": content},
            {"role": "user", "content": "请严格按照JSON格式返回，必须包含choices字段。"},
        ]
        try:
            response = await llm_client.chat_completion(messages=retry_messages, temperature=0)
            retry_content = response["choices"][0]["message"]["content"]
            story, choices, _, _ = _parse_llm_response(retry_content)
        except Exception:
            choices = ["继续"]

    memory_manager.add_turn(session, command, content)
    await memory_manager.compress_if_needed(session)
    # 增加全局回合计数
    session.turn_count = getattr(session, 'turn_count', 0) + 1

    # ===== 游戏结束检查（在新 HP/Sanity 更新之后）=====
    if session.status.hp <= 0:
        death_narrative = await _generate_death_narrative(session)
        session.status.is_game_over = True
        session.status.game_over_reason = "death"
        return death_narrative, ["重新开始"], {}
    if session.status.sanity <= 0:
        madness_narrative = await _generate_madness_narrative(session)
        session.status.is_game_over = True
        session.status.game_over_reason = "madness"
        return madness_narrative, ["重新开始"], {}
    chapter_end_detected = parse_chapter_end_marker(content)
    if chapter_end_detected:
        # 重置 chapter_round
        session.status.chapter_round = 0
        # 检查是否通关（第4章结束）
        if session.status.current_chapter >= 4:
            session.status.is_game_over = True
            session.status.game_over_reason = "victory"
            # victory 故事直接用 LLM 输出的内容
            return story, ["重新开始"], {}
        else:
            # 触发章节奖励（不是第4章）
            await generate_chapter_reward(session)
            # 进入下一章
            session.status.current_chapter += 1
    return story, choices, {}

async def generate_opening_story_llm(session: GameSession) -> tuple[str, list, dict]:
    global llm_client
    try:
        await generate_initial_skills(session)
    except Exception:
        pass
    messages = build_chapter_title_prompt(session.job.value)
    chapter_title = "未知的冒险"
    chapter_desc = "一段神秘的经历"
    try:
        response = await llm_client.chat_completion(messages=messages, max_tokens=100, temperature=0.9)
        content = response["choices"][0]["message"]["content"]
        _, json_str = _extract_json(content)
        data = json.loads(json_str)
        chapter_title = data.get("title", chapter_title)
        chapter_desc = data.get("description", chapter_desc)
    except Exception:
        pass
    chapter_outline = await generate_chapter_outline(chapter_title, chapter_desc)
    session.chapter_outline = chapter_outline
    session.current_chapter = chapter_title
    session.status.chapter_round_max = 40
    session.status.chapter_round = 0

    ret = await process_command_llm(session, "游戏开始")
    return ret
