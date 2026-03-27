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
