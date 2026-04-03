# AI 文字冒险 | AI Text Adventure

[English](./README.en.md)

AI 驱动的日式玄幻克苏鲁风格文字冒险游戏。

每次开局随机生成全新章节主题，支持 8 种职业、技能升级、物品获取、理智值系统。

## 技术栈

- **后端**: Python 3.10+ / FastAPI / Uvicorn
- **前端**: React 18 / TypeScript / Vite / Pico CSS
- **CLI**: Typer / Rich
- **LLM**: 支持 GLM / OpenRouter / MiniMax（通过环境变量切换）

## 快速开始

### 1. 环境变量

```bash
cp .env.example .env
```

编辑 `.env`:

```
LLM_PROVIDER=glm          # openrouter / minimax / glm
API_KEY=your_key
BASE_URL=https://open.bigmodel.cn/api/paas/v4
MODEL=glm-4.7
TEMPERATURE=0.7
MAX_TOKENS=500
```

### 2. 启动后端

```bash
pip install -r requirements.txt
python -m server.main
```

服务运行在 `http://localhost:8000`

### 3. 启动前端

```bash
cd web
npm install
npm run dev
```

开发服务器运行在 `http://localhost:3000`，自动代理 `/api` 请求到后端。

### 4. CLI 客户端（可选）

```bash
pip install -e .
ai-game start --username 冒险者
```

## 游戏特性

- **8 种职业**: 战士、法师、牧师、召唤师、机械师、兽人战士、亡灵法师、暗影猎人
- **随机章节**: 每次开局由 LLM 生成不同的章节主题和剧情大纲
- **技能系统**: 3-4 个初始技能，章节奖励升级（降低 MP 消耗和冷却），技能冷却机制
- **物品系统**: LLM 通过 JSON 字段指明物品获取，3 回合拾取冷却防止重复
- **理智值**: 随剧情推进积累理智伤害，触发不同效果（轻微不安 → 终末疯狂）
- **4 层记忆架构**: 即时记忆（8条）→ 场景记忆（摘要）→ 长期记忆（事件/关系/事实）→ RAG 知识库（BM25）
- **多结局**: 死亡、疯狂、通关

## 项目结构

```
├── server/                 # Python 后端
│   ├── main.py             # FastAPI 入口
│   ├── api/routes.py       # API 端点
│   ├── models/game.py      # Pydantic 数据模型
│   ├── game/
│   │   ├── story.py        # 核心：LLM 故事生成、响应解析
│   │   ├── memory.py       # 3 层记忆 + 异步压缩
│   │   ├── knowledge.py    # BM25 RAG 检索器（纯 Python）
│   │   ├── persistence.py  # 存档管理
│   │   ├── sanity.py       # 理智值系统
│   │   ├── state.py        # 内存会话管理
│   │   └── text_parsers.py # 正则解析器
│   └── llm/
│       ├── provider.py     # LLM 工厂（环境变量调度）
│       └── prompts.py      # Prompt 模板
├── client/cli/             # Typer CLI 客户端
├── web/                    # React 前端
│   └── src/
│       ├── App.tsx
│       ├── components/
│       ├── stores/
│       └── index.css
├── tests/                  # pytest 测试
├── docs/
│   └── api.md              # API 接口文档
└── .env.example
```

## 测试

```bash
# 全部测试
python -m pytest -v

# 单个文件
python -m pytest tests/server/test_models.py -v

# 单个函数
python -m pytest tests/server/test_parsers.py::test_parse_skill_markers_raw_llm_output_format -v

# 跳过已知失败的测试
python -m pytest --ignore=tests/server/test_story_llm.py --ignore=tests/server/test_routes_llm.py
```

## API 文档

- [接口文档](docs/api.md) — 完整的请求/响应说明
- Swagger: 启动后端后访问 `http://localhost:8000/docs`

## 构建

```bash
# 前端生产构建
cd web && npm run build
```

## License

MIT
