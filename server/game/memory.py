from typing import List

from server.models.game import GameSession, MajorEvent, MemoryLong, Relationship


class MemoryManager:
    MAX_IMMEDIATE_MESSAGES = 6

    def add_turn(self, session: GameSession, command: str, story: str) -> None:
        session.turn_count += 1
        session.memory_immediate.append({"role": "user", "content": command})
        session.memory_immediate.append({"role": "assistant", "content": story})
        session.history.append(story)

    def compress_if_needed(self, session: GameSession) -> None:
        while len(session.memory_immediate) > self.MAX_IMMEDIATE_MESSAGES:
            if len(session.memory_immediate) < 2:
                break
            user_msg = session.memory_immediate.pop(0).get("content", "")
            assistant_msg = session.memory_immediate.pop(0).get("content", "")
            turn_num = session.turn_count
            summary = f"第{turn_num}轮：{user_msg[:20]}... → {assistant_msg[:30]}..."
            if session.memory_scene:
                session.memory_scene = session.memory_scene + "\n" + summary
            else:
                session.memory_scene = summary
            if len(session.memory_scene) > 200:
                session.memory_scene = session.memory_scene[-200:]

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
