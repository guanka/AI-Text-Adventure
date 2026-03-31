 
import pytest
from server.game.text_parsers import (
    parse_chapter_end_marker,
    parse_game_over_marker,
)
from server.models.game import GameStatus, GameResponse, GameStatusPublic


class TestChapterEndMarker:
    def test_chapter_end_detected(self):
        assert parse_chapter_end_marker('前方【章节结束】') is True

    def test_chapter_end_not_detected(self):
        assert parse_chapter_end_marker('普通文本') is False


class TestGameOverMarker:
    def test_game_over_victory(self):
        assert parse_game_over_marker('【游戏通关】') == 'victory'

    def test_game_over_not_detected(self):
        assert parse_game_over_marker('普通文本') is None


class TestGameStatusFields:
    def test_current_chapter_default(self):
        status = GameStatus()
        assert status.current_chapter == 1

    def test_is_game_over_default(self):
        status = GameStatus()
        assert status.is_game_over is False

    def test_game_over_reason_default(self):
        status = GameStatus()
        assert status.game_over_reason is None


class TestGameResponseFields:
    def test_game_over_field_exists(self):
        from server.models.game import GameResponse
        assert 'game_over' in GameResponse.model_fields
