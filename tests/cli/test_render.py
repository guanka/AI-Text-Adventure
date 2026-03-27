import pytest
from client.cli.render import Renderer, PlainRenderer, RichRenderer
from client.cli.api_client import GameStatus


def test_plain_renderer_story(capsys):
    renderer = PlainRenderer()
    renderer.story("Test story text")
    captured = capsys.readouterr()
    assert "Test story text" in captured.out


def test_plain_renderer_choices(capsys):
    renderer = PlainRenderer()
    renderer.choices(["选项1", "选项2"])
    captured = capsys.readouterr()
    assert "选项1" in captured.out
    assert "选项2" in captured.out
    assert "[1]" in captured.out


def test_plain_renderer_status(capsys):
    renderer = PlainRenderer()
    status = GameStatus(hp=80, max_hp=100, level=2, job="法师")
    renderer.status(status)
    captured = capsys.readouterr()
    assert "法师" in captured.out
    assert "80/100" in captured.out


def test_rich_renderer_story(capsys):
    renderer = RichRenderer()
    renderer.story("Test story text")
    captured = capsys.readouterr()
    assert "Test story text" in captured.out
    assert "\033[33m" in captured.out


def test_rich_renderer_choices(capsys):
    renderer = RichRenderer()
    renderer.choices(["选项A", "选项B"])
    captured = capsys.readouterr()
    assert "选项A" in captured.out
    assert "\033[36m" in captured.out


def test_rich_renderer_error(capsys):
    renderer = RichRenderer()
    renderer.error("出错了")
    captured = capsys.readouterr()
    assert "出错了" in captured.out
    assert "\033[31m" in captured.out
