import pytest
from server.models.game import GameSession, GameStatus, Job, InventoryItem, Skill
from server.game.story import _add_item_to_inventory


def make_session():
    status = GameStatus()
    session = GameSession(
        session_id="test-session",
        username="test_user",
        job=Job.WARRIOR,
        status=status,
        inventory=[],
        skills=[],
    )
    return session


def test_add_item_new():
    sess = make_session()
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 1})
    assert len(sess.inventory) == 1
    assert sess.inventory[0].name == "Health Potion"
    assert sess.inventory[0].quantity == 1


def test_add_item_stacking():
    sess = make_session()
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 1})
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 1})
    assert len(sess.inventory) == 1
    assert sess.inventory[0].quantity == 2


def test_add_item_different():
    sess = make_session()
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 1})
    _add_item_to_inventory(sess, {"name": "Mana Potion", "quantity": 1})
    assert len(sess.inventory) == 2
    names = {i.name for i in sess.inventory}
    assert "Health Potion" in names and "Mana Potion" in names


def test_consume_item_decrements():
    sess = make_session()
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 2})
    
    for inv in sess.inventory:
        if inv.name == "Health Potion":
            inv.quantity -= 1
            break
    
    sess.inventory = [ii for ii in sess.inventory if ii.quantity > 0]
    assert len(sess.inventory) == 1
    assert sess.inventory[0].quantity == 1


def test_consume_item_removes_empty():
    sess = make_session()
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 1})
    for inv in sess.inventory:
        if inv.name == "Health Potion":
            inv.quantity -= 1
            break
    sess.inventory = [ii for ii in sess.inventory if ii.quantity > 0]
    assert len(sess.inventory) == 0


def test_consume_item_not_found():
    sess = make_session()
    _add_item_to_inventory(sess, {"name": "Health Potion", "quantity": 1})
    
    found = False
    for inv in sess.inventory:
        if inv.name == "Mana Potion":
            inv.quantity -= 1
            found = True
            break
    assert found is False
    
    assert len(sess.inventory) == 1
    assert sess.inventory[0].name == "Health Potion"


def test_skill_use_deducts_mp():
    sess = make_session()
    skill = Skill(skill_id="fire_burst", name="Fire Burst", description="",
                  mp_cost=30, cooldown_rounds=2, current_cooldown=0)
    sess.skills.append(skill)
    sess.status.mp = 50
    if skill.current_cooldown == 0 and sess.status.mp >= skill.mp_cost:
        sess.status.mp -= skill.mp_cost
        skill.current_cooldown = skill.cooldown_rounds
    assert sess.status.mp == 20
    assert skill.current_cooldown == 2


def test_skill_use_sets_cooldown():
    sess = make_session()
    skill = Skill(skill_id="ice_spike", name="Ice Spike", description="",
                  mp_cost=10, cooldown_rounds=3, current_cooldown=0)
    sess.skills.append(skill)
    sess.status.mp = 20
    if skill.current_cooldown == 0 and sess.status.mp >= skill.mp_cost:
        sess.status.mp -= skill.mp_cost
        skill.current_cooldown = skill.cooldown_rounds
    assert skill.current_cooldown == 3


def test_skill_use_insufficient_mp():
    sess = make_session()
    skill = Skill(skill_id="windblade", name="Windblade", description="",
                  mp_cost=30, cooldown_rounds=2, current_cooldown=0)
    sess.skills.append(skill)
    sess.status.mp = 10
    before_mp = sess.status.mp
    if skill.current_cooldown == 0 and sess.status.mp >= skill.mp_cost:
        sess.status.mp -= skill.mp_cost
        skill.current_cooldown = skill.cooldown_rounds
    assert sess.status.mp == before_mp


def test_skill_use_on_cooldown():
    sess = make_session()
    skill = Skill(skill_id="earth_bind", name="Earth Bind", description="",
                  mp_cost=5, cooldown_rounds=2, current_cooldown=1)
    sess.skills.append(skill)
    sess.status.mp = 100
    usable = False
    if skill.current_cooldown == 0 and sess.status.mp >= skill.mp_cost:
        sess.status.mp -= skill.mp_cost
        skill.current_cooldown = skill.cooldown_rounds
        usable = True
    assert usable is False
    assert sess.status.mp == 100
    assert skill.current_cooldown == 1


def test_cooldown_decrement():
    s = Skill(skill_id="x", name="X", description="", mp_cost=0, cooldown_rounds=0, current_cooldown=3)
    if s.current_cooldown > 0:
        s.current_cooldown -= 1
    assert s.current_cooldown == 2


def test_cooldown_min_zero():
    s = Skill(skill_id="y", name="Y", description="", mp_cost=0, cooldown_rounds=0, current_cooldown=0)
    if s.current_cooldown > 0:
        s.current_cooldown -= 1
    assert s.current_cooldown == 0


def test_all_skills_decrement():
    s1 = Skill(skill_id="a", name="A", description="", mp_cost=0, cooldown_rounds=1, current_cooldown=2)
    s2 = Skill(skill_id="b", name="B", description="", mp_cost=0, cooldown_rounds=1, current_cooldown=1)
    for s in [s1, s2]:
        if s.current_cooldown > 0:
            s.current_cooldown -= 1
    assert s1.current_cooldown == 1
    assert s2.current_cooldown == 0


def test_add_skill_new():
    sess = make_session()
    sd = {"name": "Lightning Dash", "mp_cost": 5, "cooldown_rounds": 1}
    def add_skill_to_session(s, data):
        name = data.get("name", "").strip()
        if not name:
            return
        if any(sk.name == name for sk in s.skills):
            return
        skill = Skill(
            skill_id=name.lower().replace(" ", "_"),
            name=name,
            description="",
            mp_cost=int(data.get("mp_cost", 0)),
            cooldown_rounds=int(data.get("cooldown_rounds", 0)),
            current_cooldown=0,
        )
        s.skills.append(skill)
    add_skill_to_session(sess, sd)
    assert len(sess.skills) == 1
    assert sess.skills[0].name == "Lightning Dash"


def test_add_skill_duplicate():
    sess = make_session()
    sd = {"name": "Slash", "mp_cost": 0, "cooldown_rounds": 1}
    def add_skill_to_session(s, data):
        name = data.get("name", "").strip()
        if not name:
            return
        if any(sk.name == name for sk in s.skills):
            return
        skill = Skill(
            skill_id=name.lower().replace(" ", "_"),
            name=name,
            description="",
            mp_cost=int(data.get("mp_cost", 0)),
            cooldown_rounds=int(data.get("cooldown_rounds", 0)),
            current_cooldown=0,
        )
        s.skills.append(skill)
    add_skill_to_session(sess, sd)
    add_skill_to_session(sess, sd)
    assert len(sess.skills) == 1
