import pytest
from server.game.state import GameStateManager
from server.models.game import Job

def test_create_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.WARRIOR)
    assert session.username == "test"
    assert session.job == Job.WARRIOR
    assert session.session_id is not None
    assert len(session.session_id) == 8

def test_get_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.MAGE)
    found = manager.get_session(session.session_id)
    assert found is not None
    assert found.username == "test"
    assert found.job == Job.MAGE

def test_get_nonexistent():
    manager = GameStateManager()
    found = manager.get_session("invalid")
    assert found is None

def test_update_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.PRIEST)
    session.status.hp = 80
    manager.update_session(session)
    found = manager.get_session(session.session_id)
    assert found.status.hp == 80

def test_delete_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.SUMMONER)
    manager.delete_session(session.session_id)
    found = manager.get_session(session.session_id)
    assert found is None
