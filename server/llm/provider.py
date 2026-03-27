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

        if provider == LLMProvider.MINIMAX.value:
            return MinimaxClient()
        elif provider == LLMProvider.GLM.value:
            return GLMClient()
        else:
            return OpenRouterClient()

    @staticmethod
    def get_default_model(provider: Optional[str] = None) -> str:
        provider = (provider or os.getenv("LLM_PROVIDER", "openrouter")).lower()

        if provider == LLMProvider.MINIMAX.value:
            return os.getenv("MINIMAX_MODEL", "MiniMax-M2.7")
        elif provider == LLMProvider.GLM.value:
            return os.getenv("GLM_MODEL", "glm-4")
        else:
            return os.getenv("MODEL", "nvidia/nemotron-3-super-120b-a12b:free")
