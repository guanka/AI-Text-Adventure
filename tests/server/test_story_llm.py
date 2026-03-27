# tests/server/test_story_llm.py
import pytest
from unittest.mock import AsyncMock, patch
from server.game.state import GameStateManager
from server.models.game import Job
from server.game.story import (
    generate_opening_story_llm, process_choice_llm, 
    process_command_llm, initialize_llm, _generate_opening_simple
)

@pytest.mark.asyncio
async def test_generate_opening_story_llm():
    with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}):
        initialize_llm("test-key")
        manager = GameStateManager()
        session = manager.create_session("test", Job.WARRIOR)
        story, choices = await generate_opening_story_llm(session)
        assert "战士" in story or "warrior" in story.lower()
        assert len(choices) > 0

@pytest.mark.asyncio
async def test_generate_opening_fallback():
    manager = GameStateManager()
    session = manager.create_session("test", Job.WARRIOR)
    story, choices = await generate_opening_story_llm(session)
    assert len(story) > 0
    assert len(choices) == 3

@pytest.mark.asyncio
async def test_process_choice_llm():
    with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}):
        initialize_llm("test-key")
        manager = GameStateManager()
        session = manager.create_session("test", Job.MAGE)
        session.current_story = "测试场景"
        story, choices = await process_choice_llm(session, 0)
        assert len(story) > 0

@pytest.mark.asyncio
async def test_process_command_llm():
    with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}):
        initialize_llm("test-key")
        manager = GameStateManager()
        session = manager.create_session("test", Job.PRIEST)
        session.current_story = "测试场景"
        story, choices = await process_command_llm(session, "look")
        assert "观察" in story or len(story) > 0
