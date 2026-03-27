# AI 驱动文字冒险游戏 — CLI 客户端设计

**版本**: v1.0
**日期**: 2026-03-26
**状态**: 设计完成

---

## 一、概述

### 1.1 设计目标

为 AI 驱动的日式玄幻克苏鲁文字冒险游戏增加命令行客户端，允许玩家通过终端游玩。

### 1.2 架构定位

CLI 作为游戏的前端之一，与 Web 前端共享同一个 FastAPI 后端：

```
┌─────────────────────────────────────────────────────────┐
│                    游戏服务器 (FastAPI)                  │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │
│  │ 游戏状态 │  │ LLM API │  │ ChromaDB │  │ OpenAI  │   │
│  └────┬────┘  └─────────┘  └─────────┘  └─────────┘   │
└─────────────────────────────────────────────────────────┘
          │                               │
          ▼                               ▼
   ┌──────────────┐              ┌──────────────┐
   │  Web 前端    │              │  Python CLI  │
   │  (React)     │              │  (typer)     │
   └──────────────┘              └──────────────┘
```

### 1.3 核心特性

| 特性 | 描述 |
|------|------|
| 双模式输出 | `--plain` 纯文字模式 / 默认彩色样式 |
| 混合输入 | 选项选择(数字) + 直接命令 |
| 会话管理 | 后端管理游戏状态，CLI 负责显示和输入 |
| 配置管理 | `~/.ai-game/config.json` 存储配置 |

---

## 二、技术选型

### 2.1 依赖

| 库 | 用途 | 说明 |
|---|------|------|
| **typer** | CLI 框架 | Python 最现代的 CLI 库，支持自动生成帮助 |
| **rich** | 富文本渲染 | 彩色输出、表格、进度条（可选） |
| **httpx** | HTTP 客户端 | 同步/异步请求，支持 WebSocket |
| **pydantic** | 数据验证 | API 响应校验 |

### 2.2 项目结构

```
client/
└── cli/
    ├── main.py              # 入口点 (typer app)
    ├── __init__.py
    ├── config.py            # 配置管理 (config.json)
    ├── api_client.py        # FastAPI 通信 (httpx)
    ├── render.py            # 输出渲染器
    └── commands/
        ├── __init__.py
        ├── game.py          # 游戏主循环
        ├── login.py         # 登录/注册
        └── save.py          # 存档管理
```

---

## 三、功能模块

### 3.1 配置管理 (config.py)

**配置文件路径**: `~/.ai-game/config.json`

```json
{
  "server_url": "http://localhost:8000",
  "style": "rich",
  "username": ""
}
```

**功能**:
- 读取/写入用户配置
- 验证配置有效性
- 提供默认值

### 3.2 API 客户端 (api_client.py)

**基础端点**:

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/game/start` | POST | 开始新游戏（选择职业） |
| `/api/game/continue` | POST | 继续游戏（恢复会话） |
| `/api/game/choice` | POST | 提交选择 |
| `/api/game/command` | POST | 提交命令 |
| `/api/game/status` | GET | 获取角色状态 |
| `/api/game/story` | GET | 获取当前故事文本 |

### 3.3 渲染器 (render.py)

**输出模式**:

| 模式 | 描述 | 使用场景 |
|------|------|----------|
| `plain` | 无颜色、无 emoji、无边框 | 旧终端、屏幕阅读器 |
| `rich` | 颜色高亮 + emoji + 边框 | 现代终端 |

**渲染方法**:

```python
class Renderer:
    def story(self, text: str, /):
        """渲染故事叙述（打字机效果可选）"""

    def choices(self, choices: list[str], /):
        """渲染选项列表"""

    def status(self, status: GameStatus, /):
        """渲染角色状态"""

    def combat(self, event: CombatEvent, /):
        """渲染战斗信息"""

    def error(self, message: str, /):
        """渲染错误信息"""
```

### 3.4 命令处理器

**内置命令**:

| 命令 | 别名 | 描述 |
|------|------|------|
| `look` | `l` | 查看当前场景描述 |
| `inventory` | `i` | 查看背包物品 |
| `status` | `s` | 查看角色状态 |
| `help` | `h` | 显示帮助 |
| `quit` | `q` | 退出游戏 |

**选项选择**: 输入数字 `1-9` 选择选项

---

## 四、交互流程

### 4.1 启动流程

```
$ ai-game
├── 读取配置文件 (~/.ai-game/config.json)
├── 连接到服务器
├── 验证会话（自动登录）
└── 显示主菜单
```

### 4.2 主循环

```
┌─────────────────────────────────────┐
│           游戏主循环                  │
├─────────────────────────────────────┤
│ 1. 接收输入（选项 或 命令）            │
│ 2. 发送到后端 API                     │
│ 3. 接收响应（故事文本 + 新选项）        │
│ 4. 渲染输出                           │
│ 5. 重复                              │
└─────────────────────────────────────┘
```

### 4.3 游戏流程

```
开始游戏
    │
    ▼
┌─────────┐     ┌─────────┐
│选择职业│ ──► │选择章节│
└─────────┘     └─────────┘
    │               │
    ▼               ▼
┌─────────────────────────┐
│      游戏主循环          │
│  故事叙述 → 选项/命令 → AI响应 │
└─────────────────────────┘
    │
    ▼
退出游戏 → 保存记录
```

---

## 五、API 规格

### 5.1 开始新游戏

**请求**:
```json
POST /api/game/start
{
  "username": "player1",
  "job": "warrior"
}
```

**响应**:
```json
{
  "session_id": "abc123",
  "story": "你醒来发现自己身处一个陌生的村庄...",
  "choices": [
    "询问村民关于失踪事件",
    "前往案发现场调查",
    "先在村庄里逛逛"
  ],
  "status": {
    "hp": 100,
    "max_hp": 100,
    "level": 1,
    "job": "战士"
  }
}
```

### 5.2 提交选择

**请求**:
```json
POST /api/game/choice
{
  "session_id": "abc123",
  "choice_index": 0
}
```

### 5.3 提交命令

**请求**:
```json
POST /api/game/command
{
  "session_id": "abc123",
  "command": "look"
}
```

---

## 六、命令行接口

### 6.1 全局选项

| 选项 | 描述 |
|------|------|
| `--server URL` | 指定服务器地址 |
| `--style {plain,rich}` | 输出样式（默认: rich） |
| `--config PATH` | 指定配置文件路径 |
| `--help` | 显示帮助 |

### 6.2 子命令

```
ai-game start [OPTIONS]     # 开始新游戏
ai-game continue [OPTIONS]  # 继续游戏
ai-game login [OPTIONS]     # 登录/注册
ai-game config [OPTIONS]    # 管理配置
```

---

## 七、错误处理

| 错误类型 | 处理方式 |
|----------|----------|
| 网络连接失败 | 显示错误提示，提供重试选项 |
| 服务器错误 | 显示错误信息，保存当前状态 |
| 无效输入 | 显示有效选项提示 |
| 会话过期 | 提示重新登录 |

---

## 八、待办事项

### Phase 1: 基础 CLI 框架
- [ ] 创建项目结构 (`client/cli/`)
- [ ] 实现配置管理 (`config.py`)
- [ ] 实现 API 客户端 (`api_client.py`)
- [ ] 实现渲染器 (`render.py`)

### Phase 2: 游戏命令
- [ ] 实现主循环 (`main.py`)
- [ ] 实现内置命令 (`look`, `inventory`, `status` 等)
- [ ] 实现选项选择

### Phase 3: 完善功能
- [ ] 支持彩色/纯文字双模式
- [ ] 错误处理和重试机制
- [ ] 帮助系统

---

## 九、参考资料

- [typer 文档](https://typer.tiangolo.com/)
- [rich 文档](https://rich.readthedocs.io/)
- [httpx 文档](https://www.python-httpx.org/)
