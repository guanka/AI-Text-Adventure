# OpenRouter LLM 集成实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 集成 OpenRouter LLM 到 FastAPI 后端，实现真正的 AI 叙事功能

**Architecture:** 通过 httpx 调用 OpenRouter API，使用流式响应实现实时打字机效果

**Tech Stack:** Python 3.11+, httpx, pydantic, FastAPI

---

## Task 1: OpenRouter 客户端 (server/llm/openrouter.py)

**文件:**
- Create: `server/llm/openrouter.py`
- Create: `tests/server/test_openrouter.py`

**Step 1: 创建 OpenRouter 客户端**

```python
# server/llm/openrouter.py
import os
from typing import Optional
import httpx

class OpenRouterClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.base_url = "https://openrouter.ai/api/v1"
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
        """发送聊天完成请求"""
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
        response.raise_for_status()
        return response.json()
    
    async def chat_completion_stream(
        self,
        model: str,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 500
    ):
        """发送流式聊天完成请求"""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }
        
        async with self.client.stream(
            "POST",
            f"{self.base_url}/chat/completions",
            json=payload
        ) as response:
            response.raise_for_status()
            async for chunk in response.aiter_bytes():
                yield chunk.decode()
    
    async def close(self):
        await self.client.aclose()
```

**Step 2: 创建测试**

```python
# tests/server/test_openrouter.py
import pytest
from unittest.mock import AsyncMock, patch
from server.llm.openrouter import OpenRouterClient

def test_openrouter_client_init():
    with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}):
        client = OpenRouterClient()
        assert client.api_key == "test-key"
        assert client.base_url == "https://openrouter.ai/api/v1"

@pytest.mark.asyncio
async def test_chat_completion():
    async with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}):
        client = OpenRouterClient()
        with patch.object(client.client, "post") as mock_post:
            mock_response = AsyncMock()
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "测试响应"}}]
            }
            mock_response.raise_for_status.return_value = None
            mock_post.return_value = mock_response
            
            result = await client.chat_completion(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "你好"}]
            )
            
            assert result["choices"][0]["message"]["content"] == "测试响应"
```

**Step 3: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_openrouter.py -v
```

**Step 4: 提交**

```bash
git add server/llm/openrouter.py tests/server/test_openrouter.py
git commit -m "feat(llm): add OpenRouter client"
```

---

## Task 2: LLM 提示词模板 (server/llm/prompts.py)

**文件:**
- Create: `server/llm/prompts.py`

**Step 1: 创建提示词模板**

```python
# server/llm/prompts.py
from typing import Dict, List

# 系统提示词 - 定义游戏的基本规则
SYSTEM_PROMPT = """你是日式玄幻克苏鲁风格文字冒险游戏的 AI 叙事者。

**核心规则**：
1. 保持暗黑阴沉的基调，使用羊皮纸卷轴风格的描述语言
2. 故事中暗示玩家的理智状态，不直接显示数值
3. 嵌入克苏鲁元素：旧日存在、不可名状的恐怖、扭曲的现实
4. 职业影响叙事风格：战士感受血液呼唤、法师脑中咒语回响等

**叙事风格**：
- 使用古典日式中文表达方式（避免现代口语）
- 场景描述细腻生动，强调氛围感
- 战斗描述残酷但有克制
- 对话中保留神秘感

**回复格式**：
返回 JSON 格式：
```json
{
  "story": "故事叙述文本",
  "choices": ["选项1", "选项2", "选项3"],
  "status_update": {
    "hp_change": 10,
    "sanity_effect": "轻微幻觉"
  }
}
```

**约束**：
- 每次回复提供 2-4 个选项
- 选项应该推进剧情发展
- 避免重复相同内容"""

def build_game_prompt(
    context: str,
    player_action: str,
    current_status: Dict,
    job: str
) -> List[Dict]:
    """构建游戏提示词"""
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "system",
            "content": f"玩家职业：{job}\n当前状态：HP {current_status.get('hp', 100)}/{current_status.get('max_hp', 100)}"
        },
        {
            "role": "user",
            "content": f"前情：{context}\n玩家行动：{player_action}"
        }
    ]

def build_choice_prompt(
    context: str,
    choice_index: int,
    job: str
) -> List[Dict]:
    """构建选择后提示词"""
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"前情：{context}\n玩家选择了第 {choice_index + 1} 个选项。请生成后续剧情。"
        }
    ]

def build_command_prompt(
    context: str,
    command: str,
    job: str
) -> List[Dict]:
    """构建命令提示词"""
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"当前场景：{context}\n玩家输入命令：{command}。请生成响应。"
        }
    ]
```

**Step 2: 提交**

```bash
git add server/llm/prompts.py
git commit -m "feat(llm): add LLM prompt templates"
```

---

## Task 3: 更新故事生成器 (server/game/story.py)

**文件:**
- Modify: `server/game/story.py`
- Create: `tests/server/test_story_llm.py`

**Step 1: 集成 LLM 到故事生成器**

```python
# server/game/story.py (修改)
import json
from server.models.game import GameSession, GameStatus
from server.llm.openrouter import OpenRouterClient
from server.llm.prompts import build_game_prompt, build_choice_prompt, build_command_prompt

# LLM 客户端
llm_client = None

# 开局故事节点
OPENING_SCENE = """你醒来时发现自己身处一个陌生的村庄。

破旧的木屋、泥泞的道路、远处传来的乌鸦叫声... 这里似乎是一个偏远的小村落。

一位村民急匆匆地跑来，神色慌张地喊道：「旅人！你终于醒了！村里出大事了！」

「最近每逢血月之夜，就有村民失踪... 我们需要帮助！」

你决定..."""

async def generate_opening_story_llm(session: GameSession) -> tuple[str, list]:
    """使用 LLM 生成开局故事"""
    global llm_client
    if llm_client is None:
        # 后退到简单版本
        return _generate_opening_simple(session)
    
    try:
        messages = build_game_prompt(
            context=OPENING_SCENE,
            player_action="游戏开始",
            current_status=session.status.model_dump(),
            job=session.job.value
        )
        
        response = await llm_client.chat_completion(
            model="gpt-3.5-turbo",
            messages=messages
        )
        
        content = response["choices"][0]["message"]["content"]
        
        # 尝试解析 JSON
        try:
            data = json.loads(content)
            story = data.get("story", content)
            choices = data.get("choices", ["继续"])
            return story, choices
        except json.JSONDecodeError:
            return content, ["继续"]
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        return _generate_opening_simple(session)

async def process_choice_llm(session: GameSession, choice_index: int) -> tuple[str, list]:
    """使用 LLM 处理选择"""
    global llm_client
    if llm_client is None:
        return _process_choice_simple(session, choice_index)
    
    try:
        messages = build_choice_prompt(
            context=session.current_story,
            choice_index=choice_index,
            job=session.job.value
        )
        
        response = await llm_client.chat_completion(
            model="gpt-3.5-turbo",
            messages=messages
        )
        
        content = response["choices"][0]["message"]["content"]
        
        try:
            data = json.loads(content)
            story = data.get("story", content)
            choices = data.get("choices", ["继续"])
            # 更新状态
            status_update = data.get("status_update", {})
            if "hp_change" in status_update:
                session.status.hp += status_update["hp_change"]
            return story, choices
        except json.JSONDecodeError:
            return content, ["继续"]
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        return f"你选择了选项 {choice_index + 1}...", ["继续"]

async def process_command_llm(session: GameSession, command: str) -> tuple[str, list]:
    """使用 LLM 处理命令"""
    global llm_client
    if llm_client is None:
        return _process_command_simple(session, command)
    
    try:
        messages = build_command_prompt(
            context=session.current_story,
            command=command,
            job=session.job.value
        )
        
        response = await llm_client.chat_completion(
            model="gpt-3.5-turbo",
            messages=messages
        )
        
        content = response["choices"][0]["message"]["content"]
        
        try:
            data = json.loads(content)
            story = data.get("story", content)
            choices = data.get("choices", [])
            return story, choices
        except json.JSONDecodeError:
            return content, []
    except Exception as e:
        print(f"LLM 调用失败: {e}")
        return f"你执行了命令：{command}", []

def initialize_llm(api_key: str):
    """初始化 LLM 客户端"""
    global llm_client
    llm_client = OpenRouterClient(api_key=api_key)

def _generate_opening_simple(session: GameSession) -> tuple[str, list]:
    """简单开局生成（后退）"""
    job_intro = JOB_INTROS.get(session.job.value, "你是一名冒险者。")
    story = f"{job_intro}\n\n{OPENING_SCENE}"
    return story, OPENING_CHOICES

def _process_choice_simple(session: GameSession, choice_index: int) -> tuple[str, list]:
    """简单选择处理（后退）"""
    followups = [
        "村民告诉你：「失踪者都是在血月之夜消失的，我们怀疑与村外的吸血鬼伯爵墓穴有关...」\n\n你获得了线索：「吸血鬼伯爵」。",
        "你来到案发现场，发现地上有一些奇怪的血迹和符号... \n\n你获得了线索：「神秘符号」。",
        "你在村里转了一圈，遇到了几个村民，他们对你很好客。\n\n你了解到这个村庄叫做「枯叶村」，位于荆州边境。",
    ]
    
    if 0 <= choice_index < len(followups):
        story = followups[choice_index] + "\n\n你接下来想做什么？"
        choices = [
            "继续调查失踪事件",
            "探索村外的墓穴",
            "休息并恢复体力",
        ]
        return story, choices
    
    return "你决定静观其变...", ["继续"]

def _process_command_simple(session: GameSession, command: str) -> tuple[str, list]:
    """简单命令处理（后退）"""
    if command == "look":
        return "你仔细观察周围的环境... 这是一个典型的偏远村落，房屋破旧，但村民们看起来很友善。", []
    elif command == "inventory":
        if session.inventory:
            return f"你的背包里有：{', '.join(session.inventory)}", []
        return "你的背包是空的。", []
    elif command == "status":
        return f"状态：HP {session.status.hp}/{session.status.max_hp}，等级 {session.status.level}，职业 {session.status.job}", []
    else:
        return f"你执行了命令：{command}", []
```

**Step 2: 创建测试**

```python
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
```

**Step 3: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_story_llm.py -v
```

**Step 4: 提交**

```bash
git add server/game/story.py tests/server/test_story_llm.py
git commit -m "feat(game): integrate LLM into story generator"
```

---

## Task 4: 更新 API 路由 (server/api/routes.py)

**文件:**
- Modify: `server/api/routes.py`

**Step 1: 添加 LLM 初始化端点**

```python
# server/api/routes.py (添加路由)
from fastapi import FastAPI, HTTPException
from server.models.game import (
    GameStartRequest, GameChoiceRequest, GameCommandRequest, GameResponse
)
from server.game.state import game_state
from server.game.story import (
    generate_opening_story_llm, process_choice_llm, 
    process_command_llm, initialize_llm
)
from pydantic import BaseModel

class LLMInitRequest(BaseModel):
    api_key: str

@app.post("/api/llm/init", response_model=dict)
def init_llm(request: LLMInitRequest):
    """初始化 LLM"""
    initialize_llm(request.api_key)
    return {"status": "success", "message": "LLM initialized"}
```

**Step 2: 更新游戏路由使用 LLM**

```python
# 修改 start_game 函数
@app.post("/api/game/start", response_model=GameResponse)
async def start_game(request: GameStartRequest):
    """开始新游戏"""
    session = game_state.create_session(request.username, request.job)
    story, choices = await generate_opening_story_llm(session)
    session.current_story = story
    session.choices = choices
    game_state.update_session(session)
    
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status
    )

# 修改 make_choice 函数
@app.post("/api/game/choice", response_model=GameResponse)
async def make_choice(request: GameChoiceRequest):
    """提交选择"""
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    story, choices = await process_choice_llm(session, request.choice_index)
    session.current_story = story
    session.choices = choices
    game_state.update_session(session)
    
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status
    )

# 修改 send_command 函数
@app.post("/api/game/command", response_model=GameResponse)
async def send_command(request: GameCommandRequest):
    """发送命令"""
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    story, choices = await process_command_llm(session, request.command)
    session.current_story = story
    session.choices = choices
    game_state.update_session(session)
    
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status
    )
```

**Step 3: 添加测试**

```python
# tests/server/test_routes_llm.py (添加测试)
import pytest
from fastapi.testclient import TestClient
from server.api.routes import app

client = TestClient(app)

def test_init_llm():
    response = client.post("/api/llm/init", json={
        "api_key": "test-key"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_start_game_llm():
    with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}):
        from server.game.story import initialize_llm
        initialize_llm("test-key")
        
        from server.api.routes import app
        from fastapi.testclient import TestClient
        test_client = TestClient(app)
        
        response = test_client.post("/api/game/start", json={
            "username": "test",
            "job": "warrior"
        })
        assert response.status_code == 200
```

**Step 4: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_routes_llm.py -v
```

**Step 5: 提交**

```bash
git add server/api/routes.py tests/server/test_routes_llm.py
git commit -m "feat(api): add LLM init endpoint and update game routes"
```

---

## Task 5: 环境变量配置

**文件:**
- Modify: `server/main.py`
- Create: `.env.example`

**Step 1: 创建环境变量示例**

```bash
# .env.example
OPENROUTER_API_KEY=your_api_key_here
MODEL=gpt-3.5-turbo
TEMPERATURE=0.7
MAX_TOKENS=500
```

**Step 2: 更新 main.py 读取环境变量**

```python
# server/main.py (修改)
import os
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.api.routes import app
from dotenv import load_dotenv

load_dotenv()

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("警告：未设置 OPENROUTER_API_KEY，LLM 功能将不可用")
        print("请在 .env 文件中设置 API Key 或通过 /api/llm/init 端点初始化")
    else:
        from server.game.story import initialize_llm
        initialize_llm(api_key)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Step 3: 更新 requirements.txt**

```
python-dotenv>=1.0.0
```

**Step 4: 提交**

```bash
git add server/main.py .env.example requirements.txt
git commit -m "feat(config): add environment variables support"
```

---

## 总结

完成以上 5 个 Task 后，后端将具备：
- OpenRouter 客户端
- LLM 提示词模板（日式玄幻克苏鲁风格）
- LLM 驱动的故事生成器
- LLM 初始化 API 端点
- 环境变量支持

**下一步**: 测试完整游戏流程（CLI + Server + LLM）
