import pytest
from server.llm.provider import LLMProvider, LLMFactory


def test_llm_provider_enum():
    assert LLMProvider.OPENROUTER.value == "openrouter"
    assert LLMProvider.MINIMAX.value == "minimax"
    assert LLMProvider.GLM.value == "glm"


def test_llm_factory_create_openrouter(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    client = LLMFactory.create_client()
    assert client.__class__.__name__ == "OpenRouterClient"


def test_llm_factory_create_minimax(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "minimax")
    client = LLMFactory.create_client()
    assert client.__class__.__name__ == "MinimaxClient"


def test_llm_factory_create_glm(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "glm")
    client = LLMFactory.create_client()
    assert client.__class__.__name__ == "GLMClient"


def test_get_default_model_openrouter(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    model = LLMFactory.get_default_model()
    assert "nvidia" in model or model == "nvidia/nemotron-3-super-120b-a12b:free"


def test_get_default_model_minimax(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "minimax")
    monkeypatch.setenv("MINIMAX_MODEL", "MiniMax-M2.5")
    model = LLMFactory.get_default_model()
    assert model == "MiniMax-M2.5"


def test_get_default_model_glm(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "glm")
    monkeypatch.setenv("GLM_MODEL", "glm-5")
    model = LLMFactory.get_default_model()
    assert model == "glm-5"
