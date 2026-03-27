import pytest
from server.llm.provider import LLMProvider, LLMFactory
from server.llm.openrouter import OpenRouterClient
from server.llm.minimax import MinimaxClient
from server.llm.glm import GLMClient


def test_llm_provider_enum():
    assert LLMProvider.OPENROUTER.value == "openrouter"
    assert LLMProvider.MINIMAX.value == "minimax"
    assert LLMProvider.GLM.value == "glm"


class TestLLMFactory:
    """LLMFactory.create_client 从统一环境变量读取配置"""

    def test_create_openrouter(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "openrouter")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.setenv("MODEL", "test-model")
        client = LLMFactory.create_client()
        assert isinstance(client, OpenRouterClient)

    def test_create_minimax(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "minimax")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.setenv("MODEL", "test-model")
        client = LLMFactory.create_client()
        assert isinstance(client, MinimaxClient)

    def test_create_glm(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "glm")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.setenv("MODEL", "test-model")
        client = LLMFactory.create_client()
        assert isinstance(client, GLMClient)

    def test_default_provider_is_openrouter(self, monkeypatch):
        monkeypatch.delenv("LLM_PROVIDER", raising=False)
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.setenv("MODEL", "test-model")
        client = LLMFactory.create_client()
        assert isinstance(client, OpenRouterClient)

    def test_explicit_provider_overrides_env(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "glm")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.setenv("MODEL", "test-model")
        client = LLMFactory.create_client(provider="openrouter")
        assert isinstance(client, OpenRouterClient)

    def test_missing_api_key_returns_none(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "openrouter")
        monkeypatch.delenv("API_KEY", raising=False)
        client = LLMFactory.create_client()
        assert client is None

    def test_missing_base_url_returns_none(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "openrouter")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.delenv("BASE_URL", raising=False)
        client = LLMFactory.create_client()
        assert client is None

    def test_missing_model_returns_none(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "openrouter")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.delenv("MODEL", raising=False)
        client = LLMFactory.create_client()
        assert client is None

    def test_unsupported_provider_returns_none(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "invalid")
        monkeypatch.setenv("API_KEY", "test-key")
        monkeypatch.setenv("BASE_URL", "https://example.com/v1")
        monkeypatch.setenv("MODEL", "test-model")
        client = LLMFactory.create_client()
        assert client is None


class TestClientInit:
    """各 client 要求 api_key, base_url, model 三个参数"""

    def test_openrouter_success(self):
        client = OpenRouterClient(api_key="key", base_url="https://x.com/v1", model="m")
        assert client.api_key == "key"
        assert client.base_url == "https://x.com/v1"
        assert client.model == "m"

    def test_openrouter_missing_api_key_raises(self):
        with pytest.raises(ValueError, match="api_key.*required"):
            OpenRouterClient(base_url="https://x.com/v1", model="m")

    def test_openrouter_missing_base_url_raises(self):
        with pytest.raises(ValueError, match="base_url.*required"):
            OpenRouterClient(api_key="key", model="m")

    def test_openrouter_missing_model_raises(self):
        with pytest.raises(ValueError, match="model.*required"):
            OpenRouterClient(api_key="key", base_url="https://x.com/v1")

    def test_minimax_success(self):
        client = MinimaxClient(api_key="key", base_url="https://x.com/v1", model="m")
        assert client.api_key == "key"
        assert client.model == "m"

    def test_minimax_missing_params_raises(self):
        with pytest.raises(ValueError):
            MinimaxClient()

    def test_glm_success(self):
        client = GLMClient(api_key="key", base_url="https://x.com/v1", model="m")
        assert client.api_key == "key"
        assert client.model == "m"

    def test_glm_missing_params_raises(self):
        with pytest.raises(ValueError):
            GLMClient()
