import os
from enum import Enum
from typing import Optional
from .openrouter import OpenRouterClient
from .minimax import MinimaxClient
from .glm import GLMClient


class LLMProvider(Enum):
    OPENROUTER = "openrouter"
    MINIMAX = "minimax"
    GLM = "glm"


class LLMFactory:
    @staticmethod
    def create_client(provider: Optional[str] = None) -> Optional[object]:
        provider = (provider or os.getenv("LLM_PROVIDER", "openrouter")).lower()
        api_key=os.getenv("API_KEY")
        base_url=os.getenv("BASE_URL")
        model=os.getenv("MODEL")
        if not api_key:
            print(f"Warning: MINIMAX_API_KEY is not set. {provider} client may fail to initialize.")
            return None
        if not base_url:
            print(f"Warning: MINIMAX_BASE_URL is not set. {provider} client may fail to initialize.")
            return None
        if not model:
            print(f"Warning: MINIMAX_MODEL is not set. {provider} client may fail to initialize.")
            return None
        try:
            if provider == LLMProvider.MINIMAX.value:
                return MinimaxClient(api_key=api_key, base_url=base_url, model=model)
            elif provider == LLMProvider.GLM.value:
                return GLMClient(api_key=api_key, base_url=base_url, model=model)
            elif provider == LLMProvider.OPENROUTER.value:
                return OpenRouterClient(api_key=api_key, base_url=base_url, model=model)
            else:
                print(f"Unsupported LLM provider: {provider}")
                return None
        except ValueError as e:
            print(f"Error initializing LLM client: {e}")
            return None