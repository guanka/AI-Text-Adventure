import pytest
from server.models.game import Job, GameStatus, GameSession, GameStartRequest

def test_job_enum():
    assert Job.WARRIOR == "warrior"
    assert Job.MAGE == "mage"
    assert Job.NECROMANCER == "necromancer"

def test_game_status_default():
    status = GameStatus()
    assert status.hp == 100
    assert status.max_hp == 100
    assert status.level == 1
    assert status.job == "warrior"

def test_game_status_custom():
    status = GameStatus(hp=80, max_hp=100, level=2, job="mage")
    assert status.hp == 80
    assert status.job == "mage"

def test_game_start_request():
    req = GameStartRequest(username="test", job=Job.WARRIOR)
    assert req.username == "test"
    assert req.job == Job.WARRIOR
