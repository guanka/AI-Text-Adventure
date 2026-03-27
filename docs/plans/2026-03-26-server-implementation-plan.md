# FastAPI 后端实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现 FastAPI 后端，为 CLI 和 Web 前端提供游戏 API

**Architecture:** FastAPI + 内存游戏状态 + OpenRouter LLM 调用

**Tech Stack:** Python 3.11+, FastAPI, httpx, Pydantic

---

## 准备工作

### Step 1: 创建项目结构

**命令:**
```bash
mkdir -p /home/guanka/code/ai/ai-game/server/api
mkdir -p /home/guanka/code/ai/ai-game/server/models
mkdir -p /home/guanka/code/ai/ai-game/server/llm
mkdir -p /home/guanka/code/ai/ai-game/server/game
mkdir -p /home/guanka/code/ai/ai-game/tests/server
touch /home/guanka/code/ai/ai-game/server/__init__.py
touch /home/guanka/code/ai/ai-game/server/api/__init__.py
touch /home/guanka/code/ai/ai-game/server/models/__init__.py
touch /home/guanka/code/ai/ai-game/server/llm/__init__.py
touch /home/guanka/code/ai/ai-game/server/game/__init__.py
touch /home/guanka/code/ai/ai-game/tests/server/__init__.py
```

---

## Task 1: 数据模型 (server/models/)

**文件:**
- Create: `server/models/game.py`
- Create: `tests/server/test_models.py`

**Step 1: 创建数据模型**

```python
# server/models/game.py
from pydantic import BaseModel
from typing import Optional
from enum import Enum

class Job(str, Enum):
    WARRIOR = "warrior"
    MAGE = "mage"
    PRIEST = "priest"
    SUMMONER = "summoner"
    MECHANIC = "mechanic"
    ORC = "orc"
    NECROMANCER = "necromancer"
    SHADOW_HUNTER = "shadow_hunter"

class GameStatus(BaseModel):
    hp: int = 100
    max_hp: int = 100
    mp: int = 50
    max_mp: int = 50
    level: int = 1
    job: str = "warrior"
    exp: int = 0

class GameSession(BaseModel):
    session_id: str
    username: str
    job: Job
    status: GameStatus
    current_story: str = ""
    choices: list[str] = []
    inventory: list[str] = []
    clue_count: int = 0

class GameStartRequest(BaseModel):
    username: str
    job: Job

class GameChoiceRequest(BaseModel):
    session_id: str
    choice_index: int

class GameCommandRequest(BaseModel):
    session_id: str
    command: str

class GameResponse(BaseModel):
    session_id: str
    story: str
    choices: list[str]
    status: GameStatus
```

**Step 2: 创建测试**

```python
# tests/server/test_models.py
import pytest
from server.models.game import Job, GameStatus, GameSession, GameStartRequest

def test_job_enum():
    assert Job.WARRIOR == "warrior"
    assert Job.MAGE == "mage"

def test_game_status_default():
    status = GameStatus()
    assert status.hp == 100
    assert status.max_hp == 100
    assert status.level == 1

def test_game_start_request():
    req = GameStartRequest(username="test", job=Job.WARRIOR)
    assert req.username == "test"
    assert req.job == Job.WARRIOR
```

**Step 3: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_models.py -v
```

**Step 4: 提交**

```bash
git add server/models/game.py tests/server/test_models.py
git commit -m "feat(server): add game data models"
```

---

## Task 2: 游戏状态管理器 (server/game/state.py)

**文件:**
- Create: `server/game/state.py`
- Create: `tests/server/test_state.py`

**Step 1: 创建游戏状态管理器**

```python
# server/game/state.py
import uuid
from typing import Dict, Optional
from server.models.game import GameSession, Job, GameStatus

class GameStateManager:
    def __init__(self):
        self._sessions: Dict[str, GameSession] = {}
    
    def create_session(self, username: str, job: Job) -> GameSession:
        session_id = str(uuid.uuid4())[:8]
        status = GameStatus(job=job.value)
        session = GameSession(
            session_id=session_id,
            username=username,
            job=job,
            status=status
        )
        self._sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[GameSession]:
        return self._sessions.get(session_id)
    
    def update_session(self, session: GameSession):
        self._sessions[session.session_id] = session
    
    def delete_session(self, session_id: str):
        if session_id in self._sessions:
            del self._sessions[session_id]

# 全局单例
game_state = GameStateManager()
```

**Step 2: 创建测试**

```python
# tests/server/test_state.py
import pytest
from server.game.state import GameStateManager
from server.models.game import Job

def test_create_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.WARRIOR)
    assert session.username == "test"
    assert session.job == Job.WARRIOR
    assert session.session_id is not None

def test_get_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.MAGE)
    found = manager.get_session(session.session_id)
    assert found is not None
    assert found.username == "test"

def test_delete_session():
    manager = GameStateManager()
    session = manager.create_session("test", Job.PRIEST)
    manager.delete_session(session.session_id)
    found = manager.get_session(session.session_id)
    assert found is None
```

**Step 3: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_state.py -v
```

**Step 4: 提交**

```bash
git add server/game/state.py tests/server/test_state.py
git commit -m "feat(server): add game state manager"
```

---

## Task 3: 简单故事生成器 (server/game/story.py)

**文件:**
- Create: `server/game/story.py`
- Create: `tests/server/test_story.py`

**Step 1: 创建故事生成器**

```python
# server/game/story.py
from server.models.game import GameSession, GameStatus

# 职业初始描述
JOB_INTROS = {
    "warrior": "你是一名身经百战的战士，肌肉结实，剑术高超。",
    "mage": "你是一位掌握奥术魔法的法师，魔力充沛。",
    "priest": "你是神圣教团的牧师，信仰坚定。",
    "summoner": "你是能与异界存在交流的召唤师。",
    "mechanic": "你是精通机械与炼金的机械师。",
    "orc": "你是狂暴的半兽人，在血月之夜尤为强大。",
    "necromancer": "你是操控死亡之力的亡灵法师。",
    "shadow_hunter": "你是行走于暗影中的猎人。",
}

# 开局故事节点
OPENING_SCENE = """你醒来时发现自己身处一个陌生的村庄。

破旧的木屋、泥泞的道路、远处传来的乌鸦叫声... 这里似乎是一个偏远的小村落。

一位村民急匆匆地跑来，神色慌张地喊道：「旅人！你终于醒了！村里出大事了！」

「最近每逢血月之夜，就有村民失踪... 我们需要帮助！」

你决定..."""

OPENING_CHOICES = [
    "询问村民关于失踪事件的详情",
    "让村民带你去案发现场看看",
    "先在村庄里逛逛，熟悉环境",
]

def generate_opening_story(session: GameSession) -> tuple[str, list[str]]:
    """生成开局故事"""
    job_intro = JOB_INTROS.get(session.job.value, "你是一名冒险者。")
    story = f"{job_intro}\n\n{OPENING_SCENE}"
    return story, OPENING_CHOICES

def process_choice(session: GameSession, choice_index: int) -> tuple[str, list[str]]:
    """处理玩家选择"""
    # 简单模拟：每个选择后显示不同的后续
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

def process_command(session: GameSession, command: str) -> tuple[str, list[str]]:
    """处理内置命令"""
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
# tests/server/test_story.py
import pytest
from server.game.story import generate_opening_story, process_choice, process_command
from server.game.state import GameStateManager
from server.models.game import Job

def test_generate_opening_story():
    manager = GameStateManager()
    session = manager.create_session("test", Job.WARRIOR)
    story, choices = generate_opening_story(session)
    assert "战士" in story or "warrior" in story.lower()
    assert len(choices) == 3

def test_process_choice():
    manager = GameStateManager()
    session = manager.create_session("test", Job.MAGE)
    story, choices = process_choice(session, 0)
    assert "吸血鬼" in story

def test_process_command_look():
    manager = GameStateManager()
    session = manager.create_session("test", Job.PRIEST)
    story, choices = process_command(session, "look")
    assert "观察" in story

def test_process_command_inventory():
    manager = GameStateManager()
    session = manager.create_session("test", Job.SUMMONER)
    story, choices = process_command(session, "inventory")
    assert "空" in story

def test_process_command_status():
    manager = GameStateManager()
    session = manager.create_session("test", Job.NECROMANCER)
    story, choices = process_command(session, "status")
    assert "NECROMANCER" in story or "necromancer" in story.lower()
```

**Step 3: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_story.py -v
```

**Step 4: 提交**

```bash
git add server/game/story.py tests/server/test_story.py
git commit -m "feat(server): add story generator"
```

---

## Task 4: API 路由 (server/api/routes.py)

**文件:**
- Create: `server/api/routes.py`
- Create: `tests/server/test_routes.py`

**Step 1: 创建 API 路由**

```python
# server/api/routes.py
from fastapi import FastAPI, HTTPException
from server.models.game import (
    GameStartRequest, GameChoiceRequest, GameCommandRequest, GameResponse
)
from server.game.state import game_state
from server.game.story import generate_opening_story, process_choice, process_command

app = FastAPI(title="AI Game API", version="0.1.0")

@app.get("/")
def root():
    return {"message": "AI Game API", "version": "0.1.0"}

@app.post("/api/game/start", response_model=GameResponse)
def start_game(request: GameStartRequest):
    """开始新游戏"""
    session = game_state.create_session(request.username, request.job)
    story, choices = generate_opening_story(session)
    session.current_story = story
    session.choices = choices
    game_state.update_session(session)
    
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status
    )

@app.post("/api/game/choice", response_model=GameResponse)
def make_choice(request: GameChoiceRequest):
    """提交选择"""
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    story, choices = process_choice(session, request.choice_index)
    session.current_story = story
    session.choices = choices
    game_state.update_session(session)
    
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status
    )

@app.post("/api/game/command", response_model=GameResponse)
def send_command(request: GameCommandRequest):
    """发送命令"""
    session = game_state.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    story, choices = process_command(session, request.command)
    session.current_story = story
    session.choices = choices
    game_state.update_session(session)
    
    return GameResponse(
        session_id=session.session_id,
        story=story,
        choices=choices,
        status=session.status
    )

@app.get("/api/game/status/{session_id}", response_model=GameResponse)
def get_status(session_id: str):
    """获取游戏状态"""
    session = game_state.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return GameResponse(
        session_id=session.session_id,
        story=session.current_story,
        choices=session.choices,
        status=session.status
    )
```

**Step 2: 创建测试**

```python
# tests/server/test_routes.py
import pytest
from fastapi.testclient import TestClient
from server.api.routes import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Game API" in response.json()["message"]

def test_start_game():
    response = client.post("/api/game/start", json={
        "username": "test",
        "job": "warrior"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "test"
    assert "session_id" in data
    assert "story" in data
    assert len(data["choices"]) > 0

def test_make_choice():
    # 先创建游戏
    start_response = client.post("/api/game/start", json={
        "username": "test",
        "job": "mage"
    })
    session_id = start_response.json()["session_id"]
    
    # 选择第一个选项
    response = client.post("/api/game/choice", json={
        "session_id": session_id,
        "choice_index": 0
    })
    assert response.status_code == 200
    data = response.json()
    assert "吸血鬼" in data["story"] or "story" in data

def test_invalid_session():
    response = client.post("/api/game/choice", json={
        "session_id": "invalid",
        "choice_index": 0
    })
    assert response.status_code == 404
```

**Step 3: 运行测试**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/server/test_routes.py -v
```

**Step 4: 提交**

```bash
git add server/api/routes.py tests/server/test_routes.py
git commit -m "feat(server): add API routes"
```

---

## Task 5: 主入口 (server/main.py)

**文件:**
- Create: `server/main.py`

**Step 1: 创建主入口**

```python
# server/main.py
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.api.routes import app

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Step 2: 验证**

```bash
cd /home/guanka/code/ai/ai-game && python -c "from server.main import app; print('Server imports OK')"
```

**Step 3: 提交**

```bash
git add server/main.py
git commit -m "feat(server): add main entry point"
```

---

## Task 6: 打包配置

**文件:**
- Modify: `requirements.txt` (追加 server 依赖)
- Create: `server/README.md`

**Step 1: 更新 requirements.txt**

```
# Server
fastapi>=0.110.0
uvicorn[standard]>=0.27.0
python-multipart>=0.0.9
```

**Step 2: 创建 server README**

```markdown
# AI Game Server

FastAPI 后端服务

## 启动

```bash
pip install -r requirements.txt
python -m server.main
```

## API 文档

启动后访问 http://localhost:8000/docs 查看 Swagger 文档
```

**Step 3: 提交**

```bash
git add requirements.txt server/README.md
git commit -m "feat(server): add server README and update requirements"
```

---

## 总结

完成以上 6 个 Task 后，FastAPI 后端将具备：
- 数据模型（Job, GameStatus, GameSession）
- 游戏状态管理（创建/获取/删除会话）
- 简单故事生成器（开局+选择处理+命令处理）
- REST API 端点（start/choice/command/status）
- CORS 配置支持前端访问

**下一步**: 集成 OpenRouter LLM 实现真正的 AI 叙事
