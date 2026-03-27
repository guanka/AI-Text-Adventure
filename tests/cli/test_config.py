import pytest
from pathlib import Path
from client.cli.config import Config, ConfigManager

def test_config_default_values():
    config = Config()
    assert config.server_url == "http://localhost:8000"
    assert config.style == "rich"
    assert config.username == ""

def test_config_from_dict():
    config = Config(server_url="http://example.com", style="plain", username="test")
    assert config.server_url == "http://example.com"
    assert config.style == "plain"
    assert config.username == "test"

def test_config_manager_load_defaults():
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ConfigManager()
        manager.config_dir = Path(tmpdir)
        manager.config_file = manager.config_dir / "config.json"
        config = manager.load()
        assert config.server_url == "http://localhost:8000"

def test_config_manager_save_and_load():
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ConfigManager()
        manager.config_dir = Path(tmpdir)
        manager.config_file = manager.config_dir / "config.json"
        config = Config(server_url="http://test.com", style="plain", username="player")
        manager.save(config)
        loaded = manager.load()
        assert loaded.server_url == "http://test.com"
        assert loaded.style == "plain"
        assert loaded.username == "player"
