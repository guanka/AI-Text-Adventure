import os
import sys
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from client.cli.api_client import (
    GameStatus, GameStartRequest, GameChoiceRequest,
    GameCommandRequest, GameResponse, GameAPIClient
)


def test_game_status_model():
    status = GameStatus(hp=100, max_hp=100, level=1, job="战士")
    assert status.hp == 100
    assert status.job == "战士"


def test_game_start_request():
    req = GameStartRequest(username="test", job="warrior")
    assert req.username == "test"
    assert req.job == "warrior"


def test_game_choice_request():
    req = GameChoiceRequest(session_id="abc", choice_index=0)
    assert req.session_id == "abc"
    assert req.choice_index == 0


def test_game_command_request():
    req = GameCommandRequest(session_id="abc", command="look")
    assert req.session_id == "abc"
    assert req.command == "look"


def test_game_response_model():
    status = GameStatus(hp=100, max_hp=100, level=1, job="战士")
    resp = GameResponse(
        session_id="abc",
        story="你醒来...",
        choices=["选项1", "选项2"],
        status=status
    )
    assert resp.session_id == "abc"
    assert len(resp.choices) == 2
    assert resp.status.job == "战士"
