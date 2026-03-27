# CLI 客户端实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 AI 文字冒险游戏创建可玩的命令行客户端

**Architecture:** Python CLI 通过 httpx 调用 FastAPI 后端，typer 管理命令行结构，rich 渲染富文本输出

**Tech Stack:** Python 3.11+, typer, rich, httpx, pydantic

---

## 准备工作

### Step 1: 创建项目结构

**命令:**
```bash
mkdir -p /home/guanka/code/ai/ai-game/client/cli/commands
touch /home/guanka/code/ai/ai-game/client/cli/__init__.py
touch /home/guanka/code/ai/ai-game/client/cli/commands/__init__.py
```

---

## Task 1: 配置管理 (config.py)

**文件:**
- Create: `client/cli/config.py`
- Create: `tests/cli/test_config.py`

**Step 1: 创建测试文件**

```python
# tests/cli/test_config.py
import pytest
from pathlib import Path
from client.cli.config import Config, ConfigManager

def test_config_default_values():
    config = Config()
    assert config.server_url == "http://localhost:8000"
    assert config.style == "rich"
    assert config.username == ""

def test_config_from_dict():
    config = Config(server_url="http://example.com", style="plain")
    assert config.server_url == "http://example.com"
    assert config.style == "plain"
```

**Step 2: 运行测试验证失败**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_config.py -v
```
Expected: FAIL - ModuleNotFoundError

**Step 3: 实现 Config 类**

```python
# client/cli/config.py
from pathlib import Path
from typing import Literal
from pydantic import BaseModel
import json

class Config(BaseModel):
    server_url: str = "http://localhost:8000"
    style: Literal["plain", "rich"] = "rich"
    username: str = ""

class ConfigManager:
    def __init__(self):
        self.config_dir = Path.home() / ".ai-game"
        self.config_file = self.config_dir / "config.json"
    
    def load(self) -> Config:
        if self.config_file.exists():
            data = json.loads(self.config_file.read_text())
            return Config(**data)
        return Config()
    
    def save(self, config: Config):
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(config.model_dump_json(indent=2))
```

**Step 4: 运行测试验证通过**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_config.py -v
```
Expected: PASS

**Step 5: 提交**

```bash
git add client/cli/config.py tests/cli/test_config.py
git commit -m "feat(cli): add config management"
```

---

## Task 2: API 客户端 (api_client.py)

**文件:**
- Create: `client/cli/api_client.py`
- Create: `tests/cli/test_api_client.py`

**Step 1: 创建测试文件**

```python
# tests/cli/test_api_client.py
import pytest
from client.cli.api_client import GameAPIClient, GameStartRequest

def test_game_start_request():
    req = GameStartRequest(username="test", job="warrior")
    assert req.username == "test"
    assert req.job == "warrior"
```

**Step 2: 运行测试验证失败**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_api_client.py -v
```
Expected: FAIL - ModuleNotFoundError

**Step 3: 实现 API 客户端**

```python
# client/cli/api_client.py
from pydantic import BaseModel
from typing import Optional
from httpx import AsyncClient

class GameStatus(BaseModel):
    hp: int
    max_hp: int
    level: int
    job: str

class GameStartRequest(BaseModel):
    username: str
    job: str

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

class GameAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = AsyncClient(base_url=base_url)
    
    async def start_game(self, username: str, job: str) -> GameResponse:
        req = GameStartRequest(username=username, job=job)
        resp = await self.client.post("/api/game/start", json=req.model_dump())
        resp.raise_for_status()
        return GameResponse(**resp.json())
    
    async def make_choice(self, session_id: str, choice_index: int) -> GameResponse:
        req = GameChoiceRequest(session_id=session_id, choice_index=choice_index)
        resp = await self.client.post("/api/game/choice", json=req.model_dump())
        resp.raise_for_status()
        return GameResponse(**resp.json())
    
    async def send_command(self, session_id: str, command: str) -> GameResponse:
        req = GameCommandRequest(session_id=session_id, command=command)
        resp = await self.client.post("/api/game/command", json=req.model_dump())
        resp.raise_for_status()
        return GameResponse(**resp.json())
    
    async def close(self):
        await self.client.aclose()
```

**Step 4: 运行测试验证通过**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_api_client.py -v
```
Expected: PASS

**Step 5: 提交**

```bash
git add client/cli/api_client.py tests/cli/test_api_client.py
git commit -m "feat(cli): add API client"
```

---

## Task 3: 渲染器 (render.py)

**文件:**
- Create: `client/cli/render.py`
- Create: `tests/cli/test_render.py`

**Step 1: 创建测试文件**

```python
# tests/cli/test_render.py
import pytest
from client.cli.render import Renderer, PlainRenderer, RichRenderer

def test_plain_renderer_story(capsys):
    renderer = PlainRenderer()
    renderer.story("Test story text")
    captured = capsys.readouterr()
    assert "Test story text" in captured.out

def test_rich_renderer_story(capsys):
    renderer = RichRenderer()
    renderer.story("Test story text")
    captured = capsys.readouterr()
    assert "Test story text" in captured.out
```

**Step 2: 运行测试验证失败**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_render.py -v
```
Expected: FAIL - ModuleNotFoundError

**Step 3: 实现渲染器**

```python
# client/cli/render.py
from abc import ABC, abstractmethod
from client.cli.api_client import GameStatus

class Renderer(ABC):
    @abstractmethod
    def story(self, text: str):
        pass
    
    @abstractmethod
    def choices(self, choices: list[str]):
        pass
    
    @abstractmethod
    def status(self, status: GameStatus):
        pass
    
    @abstractmethod
    def combat(self, event: dict):
        pass
    
    @abstractmethod
    def error(self, message: str):
        pass

class PlainRenderer(Renderer):
    def story(self, text: str):
        print(f"\n{text}\n")
    
    def choices(self, choices: list[str]):
        print("\n可选行动:")
        for i, choice in enumerate(choices, 1):
            print(f"  [{i}] {choice}")
    
    def status(self, status: GameStatus):
        print(f"\n状态: {status.job} | HP: {status.hp}/{status.max_hp} | 等级: {status.level}\n")
    
    def combat(self, event: dict):
        print(f"\n战斗: {event.get('message', '')}\n")
    
    def error(self, message: str):
        print(f"\n错误: {message}\n")

class RichRenderer(Renderer):
    def story(self, text: str):
        print(f"\n\033[33m{text}\033[0m\n")
    
    def choices(self, choices: list[str]):
        print("\n可选行动:")
        for i, choice in enumerate(choices, 1):
            print(f"  [\033[36m{i}\033[0m] {choice}")
    
    def status(self, status: GameStatus):
        print(f"\n状态: \033[32m{status.job}\033[0m | HP: {status.hp}/{status.max_hp} | 等级: {status.level}\n")
    
    def combat(self, event: dict):
        print(f"\n战斗: {event.get('message', '')}\n")
    
    def error(self, message: str):
        print(f"\n\033[31m错误: {message}\033[0m\n")
```

**Step 4: 运行测试验证通过**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_render.py -v
```
Expected: PASS

**Step 5: 提交**

```bash
git add client/cli/render.py tests/cli/test_render.py
git commit -m "feat(cli): add renderer with plain and rich modes"
```

---

## Task 4: 主入口 (main.py)

**文件:**
- Create: `client/cli/main.py`
- Create: `tests/cli/test_main.py`

**Step 1: 创建测试文件**

```python
# tests/cli/test_main.py
import pytest
from typer.testing import CliRunner
from client.cli.main import app

runner = CliRunner()

def test_app_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "AI Game CLI" in result.stdout
```

**Step 2: 运行测试验证失败**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_main.py -v
```
Expected: FAIL - ModuleNotFoundError

**Step 3: 实现主入口**

```python
# client/cli/main.py
import typer
from typing import Optional
from client.cli.config import ConfigManager
from client.cli.render import Renderer, PlainRenderer, RichRenderer

app = typer.Typer(help="AI Game CLI - 文字冒险游戏命令行客户端")

_config_manager = ConfigManager()
_config = _config_manager.load()

def get_renderer() -> Renderer:
    if _config.style == "plain":
        return PlainRenderer()
    return RichRenderer()

@app.command()
def start(
    username: str = typer.Option(..., prompt=True, help="玩家名称"),
    job: str = typer.Option(..., prompt=True, help="职业 (warrior/mage/priest/summoner)"),
):
    """开始新游戏"""
    typer.echo(f"正在开始新游戏... 玩家: {username}, 职业: {job}")
    # TODO: 调用 API 开始游戏

@app.command()
def continue_game():
    """继续游戏"""
    typer.echo("继续游戏...")
    # TODO: 调用 API 继续游戏

@app.command()
def config_show():
    """显示当前配置"""
    typer.echo(f"服务器地址: {_config.server_url}")
    typer.echo(f"输出样式: {_config.style}")
    typer.echo(f"用户名: {_config.username}")

@app.callback()
def main(
    style: Optional[str] = typer.Option(None, "--style", help="输出样式 (plain/rich)"),
):
    global _config
    if style:
        _config.style = style  # type: ignore
        _config_manager.save(_config)

if __name__ == "__main__":
    app()
```

**Step 4: 运行测试验证通过**

```bash
cd /home/guanka/code/ai/ai-game && pytest tests/cli/test_main.py -v
```
Expected: PASS

**Step 5: 提交**

```bash
git add client/cli/main.py tests/cli/test_main.py
git commit -m "feat(cli): add main entry point with typer"
```

---

## Task 5: 游戏主循环

**文件:**
- Modify: `client/cli/main.py`
- Create: `client/cli/commands/game.py`

**Step 1: 创建游戏命令模块**

```python
# client/cli/commands/game.py
import asyncio
from client.cli.api_client import GameAPIClient
from client.cli.render import Renderer
from client.cli.config import Config

BUILTIN_COMMANDS = {
    "look": "查看当前场景",
    "l": "look",
    "inventory": "查看背包",
    "i": "inventory",
    "status": "查看状态",
    "s": "status",
    "help": "显示帮助",
    "h": "help",
    "quit": "退出游戏",
    "q": "quit",
}

async def game_loop(api_client: GameAPIClient, session_id: str, renderer: Renderer):
    while True:
        # 获取当前状态
        # 显示故事
        # 显示选项
        # 接收输入
        # 处理输入
        pass

async def start_new_game(config: Config, username: str, job: str, renderer: Renderer):
    api_client = GameAPIClient(config.server_url)
    try:
        response = await api_client.start_game(username, job)
        renderer.story(response.story)
        renderer.status(response.status)
        renderer.choices(response.choices)
        await game_loop(api_client, response.session_id, renderer)
    finally:
        await api_client.close()
```

**Step 2: 更新 main.py**

```python
# 在 main.py 中添加
from client.cli.commands.game import start_new_game

@app.command()
def start(
    username: str = typer.Option(..., prompt=True, help="玩家名称"),
    job: str = typer.Option(..., prompt=True, help="职业"),
):
    renderer = get_renderer()
    asyncio.run(start_new_game(_config, username, job, renderer))
```

**Step 3: 提交**

```bash
git add client/cli/commands/game.py
git commit -m "feat(cli): add game loop command"
```

---

## Task 6: 输入处理和命令解析

**文件:**
- Create: `client/cli/input_handler.py`
- Modify: `client/cli/commands/game.py`

**Step 1: 实现输入处理器**

```python
# client/cli/input_handler.py
import re
from typing import Optional, Tuple

def parse_input(user_input: str) -> Tuple[Optional[int], Optional[str]]:
    """
    解析用户输入
    返回 (choice_index, command)
    choice_index: 数字选项 (1-9)
    command: 内置命令或原样传递
    """
    user_input = user_input.strip()
    
    # 检查是否为数字选项
    if re.match(r'^[1-9]$', user_input):
        return int(user_input), None
    
    # 检查是否为内置命令
    if user_input.lower() in ["q", "quit"]:
        return None, "quit"
    
    return None, user_input

def is_builtin_command(cmd: str) -> bool:
    return cmd.lower() in BUILTIN_COMMANDS
```

**Step 2: 更新 game.py 中的 game_loop**

```python
async def game_loop(api_client: GameAPIClient, session_id: str, renderer: Renderer):
    while True:
        user_input = input("\n> ")
        choice_idx, command = parse_input(user_input)
        
        if command == "quit":
            renderer.story("感谢游玩！")
            break
        elif command == "help":
            renderer.story("可用命令: look, inventory, status, quit")
            continue
        elif command:
            response = await api_client.send_command(session_id, command)
        elif choice_idx is not None:
            response = await api_client.make_choice(session_id, choice_idx - 1)
        else:
            renderer.error("无效输入")
            continue
        
        renderer.story(response.story)
        renderer.choices(response.choices)
```

**Step 3: 提交**

```bash
git add client/cli/input_handler.py client/cli/commands/game.py
git commit -m "feat(cli): add input handling and command parsing"
```

---

## Task 7: 完善和测试

**Step 1: 创建 requirements.txt**

```
typer[all]>=0.12.0
rich>=13.0.0
httpx>=0.27.0
pydantic>=2.0.0
pytest>=8.0.0
```

**Step 2: 创建 pyproject.toml**

```toml
[project]
name = "ai-game-cli"
version = "0.1.0"
description = "AI Game CLI Client"
requires-python = ">=3.11"
dependencies = [
    "typer[all]>=0.12.0",
    "rich>=13.0.0",
    "httpx>=0.27.0",
    "pydantic>=2.0.0",
]

[project.scripts]
ai-game = "client.cli.main:app"
```

**Step 3: 创建 README.md**

```markdown
# AI Game CLI

AI 文字冒险游戏的命令行客户端。

## 安装

```bash
pip install -e .
```

## 使用

```bash
ai-game start
ai-game continue
ai-game config-show
```

## 选项

- `--style {plain,rich}` - 输出样式
- `--server URL` - 服务器地址
```

**Step 4: 提交**

```bash
git add requirements.txt pyproject.toml client/cli/README.md
git commit -m "feat(cli): add packaging and README"
```

---

## 总结

完成以上 7 个 Task 后，CLI 客户端将具备：
- 配置管理
- API 通信
- 双模式渲染器
- 主入口和子命令
- 游戏主循环
- 命令解析和输入处理
- 打包配置

**下一步**: 等待 FastAPI 后端实现后，CLI 可完整运行。
