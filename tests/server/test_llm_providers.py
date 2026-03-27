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


def test_llm_factory_default_provider(monkeypatch):
    """未设置 LLM_PROVIDER 时默认创建 OpenRouterClient"""
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    client = LLMFactory.create_client()
    assert client.__class__.__name__ == "OpenRouterClient"


def test_llm_factory_explicit_provider_override(monkeypatch):
    """传入 provider 参数时优先使用参数值"""
    monkeypatch.setenv("LLM_PROVIDER", "glm")
    client = LLMFactory.create_client(provider="openrouter")
    assert client.__class__.__name__ == "OpenRouterClient"


class TestClientModels:
    """验证各 client 内部 model 属性从环境变量读取"""

    def test_openrouter_model_from_env(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "openrouter")
        monkeypatch.setenv("OPENROUTER_MODEL", "my-test-model")
        from server.llm.openrouter import OpenRouterClient
        client = OpenRouterClient()
        assert client.model == "my-test-model"

    def test_openrouter_model_default(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "openrouter")
        monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
        from server.llm.openrouter import OpenRouterClient
        client = OpenRouterClient()
        assert client.model == "openrouter-1.0"

    def test_minimax_model_from_env(self, monkeypatch):
        monkeypatch.setenv("MINIMAX_MODEL", "MiniMax-M2.5")
        from server.llm.minimax import MinimaxClient
        client = MinimaxClient()
        assert client.model == "MiniMax-M2.5"

    def test_minimax_model_default(self, monkeypatch):
        monkeypatch.delenv("MINIMAX_MODEL", raising=False)
        from server.llm.minimax import MinimaxClient
        client = MinimaxClient()
        assert client.model == "MiniMax-M2.7"

    def test_glm_model_from_env(self, monkeypatch):
        monkeypatch.setenv("GLM_MODEL", "glm-5")
        from server.llm.glm import GLMClient
        client = GLMClient()
        assert client.model == "glm-5"

    def test_glm_model_default(self, monkeypatch):
        monkeypatch.delenv("GLM_MODEL", raising=False)
        from server.llm.glm import GLMClient
        client = GLMClient()
        assert client.model == "glm-4"

    def test_client_model_constructor_override(self):
        """构造函数 model 参数优先于环境变量"""
        from server.llm.glm import GLMClient
        client = GLMClient(model="override-model")
        assert client.model == "override-model"
