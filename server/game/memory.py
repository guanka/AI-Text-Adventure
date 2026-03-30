from typing import List, Optional

from server.models.game import GameSession, MajorEvent, MemoryLong, Relationship

COMPRESS_PROMPT = """你是一个游戏记忆压缩助手。将以下对话压缩为一句话摘要（50字以内），保留关键情节、地点和决策。
只输出摘要文本，不要输出其他内容。

对话：
玩家：{user_msg}
叙事：{assistant_msg}"""


class MemoryManager:
    MAX_IMMEDIATE_MESSAGES = 6
    MAX_SCENE_LENGTH = 500

    def __init__(self, llm_client=None):
        self._llm_client = llm_client

    def set_llm_client(self, llm_client):
        self._llm_client = llm_client

    def add_turn(self, session: GameSession, command: str, story: str) -> None:
        session.turn_count += 1
        session.memory_immediate.append({"role": "user", "content": command})
        session.memory_immediate.append({"role": "assistant", "content": story})
        session.history.append(story)

    async def compress_if_needed(self, session: GameSession) -> None:
        while len(session.memory_immediate) > self.MAX_IMMEDIATE_MESSAGES:
            if len(session.memory_immediate) < 2:
                break
            user_msg = session.memory_immediate.pop(0).get("content", "")
            assistant_msg = session.memory_immediate.pop(0).get("content", "")

            summary = await self._summarize_turn(user_msg, assistant_msg)
            if not summary:
                user_brief = user_msg[:50].replace("\n", " ")
                assistant_brief = assistant_msg[:100].replace("\n", " ")
                summary = f"玩家{user_brief}，结果{assistant_brief}"

            if session.memory_scene:
                session.memory_scene = session.memory_scene + "\n" + summary
            else:
                session.memory_scene = summary

            while len(session.memory_scene) > self.MAX_SCENE_LENGTH:
                first_newline = session.memory_scene.find("\n")
                if first_newline > 0:
                    session.memory_scene = session.memory_scene[first_newline + 1:]
                else:
                    session.memory_scene = session.memory_scene[-self.MAX_SCENE_LENGTH:]
                    break

    async def _summarize_turn(self, user_msg: str, assistant_msg: str) -> Optional[str]:
        if not self._llm_client:
            return None
        try:
            max_tokens = 400
            prompt = COMPRESS_PROMPT.format(user_msg=user_msg, assistant_msg=assistant_msg)
            messages = [{"role": "user", "content": prompt}]
            response = await self._llm_client.chat_completion(
                messages=messages, max_tokens=max_tokens, temperature=0.3
            )
            content = response["choices"][0]["message"]["content"].strip()
            if len(content) > max_tokens:
                content = content[:max_tokens]
            return content
        except Exception:
            return None

    def update_scene(self, session: GameSession, new_scene: str) -> None:
        old_scene = session.memory_scene
        if old_scene and old_scene.strip():
            session.memory_long.major_events.append(MajorEvent(event=old_scene, turn=session.turn_count))
        session.memory_scene = new_scene

    def add_relationship(self, session: GameSession, name: str, relation: str, note: str = "") -> None:
        ml: MemoryLong = session.memory_long
        for r in ml.relationships:
            if r.name == name:
                r.relation = relation
                r.note = note
                return
        ml.relationships.append(Relationship(name=name, relation=relation, note=note))

    def add_world_fact(self, session: GameSession, fact: str) -> None:
        ml: MemoryLong = session.memory_long
        if fact and fact not in ml.world_facts:
            ml.world_facts.append(fact)

    def format_long_memory(self, session: GameSession) -> str:
        ml: MemoryLong = session.memory_long
        if not (ml.major_events or ml.relationships or ml.world_facts):
            return ""
        lines: List[str] = []
        lines.append("【已知信息】")
        if ml.major_events:
            lines.append("重要事件：")
            for e in ml.major_events:
                lines.append(f"- 第{e.turn}轮：{e.event}")
        if ml.relationships:
            lines.append("角色关系：")
            for r in ml.relationships:
                note = r.note or ""
                lines.append(f"- {r.name}（{r.relation}）：{note}")
        if ml.world_facts:
            lines.append("世界事实：")
            for fact in ml.world_facts:
                lines.append(f"- {fact}")
        return "\n".join(lines)

    def format_scene_memory(self, session: GameSession) -> str:
        return session.memory_scene or ""
