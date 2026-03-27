# LLM Provider 多支持实现计划 - Minimax

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 通过环境变量 `LLM_PROVIDER` 切换 OpenRouter/Minimax，提供可扩展的 Provider 架构。

**Architecture:** 工厂模式 + 策略模式。`LLMFactory` 根据 `LLM_PROVIDER` 环境变量创建对应的 Client（`OpenRouterClient` 或 `MinimaxClient`）。两者实现统一的 `chat_completion` 接口。

**Tech Stack:** Python, httpx, 环境变量配置

---

## Task 1: 创建 MinimaxClient

**Files:**
- Create: `server/llm/minimax.py`
- Reference: `server/llm/openrouter.py` (复用模式)

**Step 1: 编写 MinimaxClient 实现**

```python
# server/llm/minimax.py
import os
from typing import Optional
import httpx

class MinimaxClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("MINIMAX_API_KEY")
        self.base_url = base_url or os.getenv("MINIMAX_BASE_URL", "https://api.minimax.io/v1")
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=60.0
        )
    
    async def chat_completion(
        self,
        model: str,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 500,
        stream: bool = False
    ) -> dict:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload
        )
        print(f"[DEBUG] Minimax response status: {response.status_code}")
        print(f"[DEBUG] Minimax response body: {response.text}")
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        await self.client.aclose()
```

**Step 2: 运行语法检查**

Run: `python -m py_compile server/llm/minimax.py`
Expected: 无输出（成功）

---

## Task 2: 创建 LLMProvider 枚举和工厂

**Files:**
- Create: `server/llm/provider.py`
- Modify: `server/llm/__init__.py`

**Step 1: 编写 provider.py**

```python
# server/llm/provider.py
import os
from enum import Enum
from typing import Optional
from .openrouter import OpenRouterClient
from .minimax import MinimaxClient

class LLMProvider(Enum):
    OPENROUTER = "openrouter"
    MINIMAX = "minimax"

class LLMFactory:
    @staticmethod
    def create_client(provider: Optional[str] = None) -> Optional[object]:
        provider = provider or os.getenv("LLM_PROVIDER", "openrouter").lower()
        
        if provider == LLMProvider.MINIMAX.value:
            return MinimaxClient()
        else:
            return OpenRouterClient()
    
    @staticmethod
    def get_default_model(provider: Optional[str] = None) -> str:
        provider = provider or os.getenv("LLM_PROVIDER", "openrouter").lower()
        
        if provider == LLMProvider.MINIMAX.value:
            return os.getenv("MINIMAX_MODEL", "MiniMax-M2.7")
        else:
            return os.getenv("MODEL", "nvidia/nemotron-3-super-120b-a12b:free")
```

**Step 2: 更新 `server/llm/__init__.py`**

```python
from .openrouter import OpenRouterClient
from .minimax import MinimaxClient
from .provider import LLMProvider, LLMFactory
from .prompts import (
    build_game_prompt,
    build_choice_prompt,
    build_command_prompt
)

__all__ = [
    "OpenRouterClient",
    "MinimaxClient", 
    "LLMProvider",
    "LLMFactory",
    "build_game_prompt",
    "build_choice_prompt",
    "build_command_prompt"
]
```

---

## Task 3: 重构 story.py 使用工厂模式

**Files:**
- Modify: `server/game/story.py` (更新 `initialize_llm` 和 LLM 调用处)

**Step 1: 更新 import 和初始化逻辑**

在 `server/game/story.py` 中：

1. 更新 import（第6-7行）:
```python
from server.llm import LLMFactory, LLMProvider
```

2. 替换 `initialize_llm` 函数:
```python
def initialize_llm(api_key: str = None):
    """初始化 LLM 客户端"""
    global llm_client
    provider = os.getenv("LLM_PROVIDER", "openrouter").lower()
    
    if provider == LLMProvider.MINIMAX.value:
        from server.llm import MinimaxClient
        llm_client = MinimaxClient(api_key=api_key)
    else:
        from server.llm import OpenRouterClient
        llm_client = OpenRouterClient(api_key=api_key)
```

3. 更新 LLM_MODEL 获取（第11行后）:
```python
LLM_MODEL = LLMFactory.get_default_model()
```

**Step 2: 运行语法检查**

Run: `python -m py_compile server/game/story.py`
Expected: 无输出（成功）

---

## Task 4: 更新 .env.example 添加新配置项

**Files:**
- Modify: `env.example`

**Step 1: 添加新配置项**

追加到 `env.example`:
```
# LLM Provider 配置
LLM_PROVIDER=openrouter  # openrouter 或 minimax

# OpenRouter 配置 (默认)
OPENROUTER_API_KEY=your_openrouter_key
MODEL=nvidia/nemotron-3-super-120b-a12b:free

# Minimax 配置 (当 LLM_PROVIDER=minimax 时使用)
MINIMAX_API_KEY=your_minimax_key
MINIMAX_BASE_URL=https://api.minimax.io/v1
MINIMAX_MODEL=MiniMax-M2.7
```

---

## Task 5: 编写测试

**Files:**
- Create: `tests/server/test_llm_providers.py`

**Step 1: 编写 Provider 工厂测试**

```python
import pytest
from server.llm.provider import LLMProvider, LLMFactory

def test_llm_provider_enum():
    assert LLMProvider.OPENROUTER.value == "openrouter"
    assert LLMProvider.MINIMAX.value == "minimax"

def test_llm_factory_create_openrouter(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    client = LLMFactory.create_client()
    assert client.__class__.__name__ == "OpenRouterClient"

def test_llm_factory_create_minimax(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "minimax")
    client = LLMFactory.create_client()
    assert client.__class__.__name__ == "MinimaxClient"

def test_get_default_model_openrouter(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    model = LLMFactory.get_default_model()
    assert "nvidia" in model or model == "nvidia/nemotron-3-super-120b-a12b:free"

def test_get_default_model_minimax(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "minimax")
    monkeypatch.setenv("MINIMAX_MODEL", "MiniMax-M2.5")
    model = LLMFactory.get_default_model()
    assert model == "MiniMax-M2.5"
```

**Step 2: 运行测试**

Run: `pytest tests/server/test_llm_providers.py -v`
Expected: 5 passed

---

## Task 6: 更新 API 路由处理 LLM 初始化

**Files:**
- Modify: `server/api/routes.py`

**Step 1: 更新 init_llm 接口**

当前 `init_llm` 硬编码使用 OpenRouterClient。更新 `initialize_llm` 的调用以支持不同 provider。

在 `server/api/routes.py` 的 `init_llm` 函数（第22-25行）保持不变，因为 `initialize_llm` 已更新为根据 `LLM_PROVIDER` 自动选择。

---

## Task 7: 验证和诊断

**Step 1: 运行所有测试**

Run: `pytest tests/server/ -v`
Expected: All tests pass

**Step 2: 运行 LSP 诊断**

Run: `lsp_diagnostics` on modified files
Expected: No errors

---

## 实现摘要

| 文件 | 操作 | 说明 |
|------|------|------|
| `server/llm/minimax.py` | 创建 | MinimaxClient 实现 |
| `server/llm/provider.py` | 创建 | Provider 枚举和工厂 |
| `server/llm/__init__.py` | 修改 | 导出新模块 |
| `server/game/story.py` | 修改 | 使用工厂创建 client |
| `env.example` | 修改 | 添加新配置项 |
| `tests/server/test_llm_providers.py` | 创建 | Provider 测试 |

---

## 使用方式

```bash
# 使用 OpenRouter (默认)
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=sk_xxx
MODEL=nvidia/nemotron-3-super-120b-a12b:free

# 使用 Minimax
LLM_PROVIDER=minimax
MINIMAX_API_KEY=xxx
MINIMAX_MODEL=MiniMax-M2.7
```

**Plan complete.**