import pytest
from typer.testing import CliRunner
from client.cli.main import app

runner = CliRunner()


def test_app_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "AI Game CLI" in result.stdout


def test_config_show():
    result = runner.invoke(app, ["config-show"])
    assert result.exit_code == 0


def test_start_command():
    result = runner.invoke(app, ["start"], input="test\nwarrior\n")
    assert result.exit_code == 0


def test_continue_command():
    result = runner.invoke(app, ["continue"])
    assert result.exit_code == 0
