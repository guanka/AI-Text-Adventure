# AI Game - AGENTS.md

## Project Overview

AI 驱动的日式玄幻克苏鲁风格文字冒险游戏。Python (FastAPI) 后端 + React (TypeScript) 前端 + Typer CLI 客户端。
包含法师/战士/牧师/召唤师等 8 种职业，4 层记忆架构（即时/场景/长期/RAG），理智值系统。

**用中文思考和回答问题。**

## Build & Run Commands

### Backend (Python 3.10+)

```bash
pip install -r requirements.txt          # Install dependencies
python -m server.main                     # Run server (port 8000)

# Tests
python -m pytest                          # Run all tests
python -m pytest tests/server/test_models.py              # Single file
python -m pytest tests/server/test_models.py::test_job_from_string -v  # Single function
python -m pytest tests/server/ -v                       # Single directory

# Skip known broken tests (safe for CI)
python -m pytest --ignore=tests/server/test_story_llm.py --ignore=tests/server/test_routes_llm.py

# Compile check (no runtime)
python -c "import py_compile; [py_compile.compile(f, doraise=True) for f in ['server/models/game.py', 'server/game/story.py']]"
```

### Frontend (Node.js / Vite)

```bash
export PATH="/home/guanka/code/ai/node-v22.14.0-linux-x64/bin:$PATH"  # System node is v12
npm install --prefix web                   # Install dependencies
npm run dev --prefix web                   # Dev server (port 3000, proxies /api)
npm run build --prefix web                 # Type check + production build
npx tsc --noEmit --project web/tsconfig.json  # Type check only
```

### CLI Client (Typer)

```bash
pip install -e .                           # Install as editable package
ai-game start --username alice             # Start new game
ai-game continue -s <session_id>           # Continue game
ai-game save --session-id <id>             # Save session
ai-game load --session-id <id>             # Load save
ai-game sessions                           # List saves
ai-game config-show                        # Show config
```

### Environment Variables (.env)

```
LLM_PROVIDER=glm          # openrouter / minimax / glm
API_KEY=your_key
BASE_URL=https://open.bigmodel.cn/api/paas/v4
MODEL=glm-4.7
TEMPERATURE=0.7
MAX_TOKENS=500
```

## Architecture

```
server/
  main.py                # Entry point: FastAPI + CORS + uvicorn
  api/routes.py          # Endpoints: POST /api/game/start|choice|command, GET /api/game/save/{id}
  models/game.py         # Pydantic models: GameSession, GameStatus, GameStatusPublic, Skill, Job enum
  game/
    story.py             # Core: LLM story generation, response parsing, skill/item usage
    memory.py            # 3-layer memory (immediate/scene/long-term), async compression
    knowledge.py         # BM25 RAG retriever (pure Python, zero external deps)
    knowledge_data.py    # 28 static game knowledge entries
    persistence.py       # Save/load (saves/{session_id}.json, overwrite)
    sanity.py            # Sanity system, triggers, trait accumulation
    state.py             # In-memory session manager singleton
    text_parsers.py      # Regex parsers: item/skill markers, use commands, chapter/game-over markers
  llm/
    provider.py          # LLMFactory: OpenRouter/Minimax/GLM (env-based dispatch)
    glm.py               # GLM API client
    minimax.py           # MiniMax API client
    openrouter.py        # OpenRouter API client
    prompts.py           # Prompt templates, message builders, skill filtering

client/cli/              # Typer CLI client
  main.py                # Commands: start, continue, save, load, sessions, config-show
  api_client.py          # HTTP client for backend API
  config.py              # ConfigManager: ~/.ai-game/config.json
  render.py              # Renderer ABC: PlainRenderer / RichRenderer
  input_handler.py       # User input handling
  commands/game.py       # Game command implementations

web/src/
  App.tsx                # Root component, view routing (start/game/session)
  api/gameApi.ts         # API client: startGame, sendAction, listSaves, loadSave
  stores/gameStore.ts    # Zustand store (gameState, isLoading, error, modal tabs)
  components/
    StatusBar.tsx        # Job name, HP bar, MP bar (no level display)
    StoryPanel.tsx       # Story narrative display
    ChoicePanel.tsx      # Choice buttons + free text input + 背包/技能 inline buttons
    StartScreen.tsx      # Game start, 8-job 2-column grid selection
    SessionList.tsx      # Save/load list
    InventoryModal.tsx   # Inventory display modal
    GameOverModal.tsx    # Game over display modal
  index.css              # Pico CSS v2 base + custom styles with CSS variables
```

### Key Data Flow

1. `POST /api/game/start` → `generate_opening_story_llm()` → LLM → `GameResponse`
2. `POST /api/game/action` → `process_command_llm()` → memory check → RAG search → LLM → `GameResponse`
3. Skill/item use: command text → `parse_use_skill_command()` / `parse_use_item_command()` → validation (MP/cooldown) → effect
4. Prompt construction order: System → Status → Chapter outline → Long memory → Scene memory → RAG → Immediate messages → User input
5. `_parse_llm_response()` handles: pure JSON, markdown code block JSON, narrative + embedded JSON → `(story, choices, status_update)`

## Code Style Guidelines

### Python

- **Imports**: stdlib → third-party → local (grouped logically, no blank line enforcement)
- **Type annotations**: On function signatures and Pydantic fields. `from typing import Optional, List, Dict, Tuple`
- **Naming**: `snake_case` functions/variables, `PascalCase` classes, `UPPER_SNAKE` constants
- **Pydantic**: Inherit `BaseModel`. `Field(default_factory=...)` for mutable defaults. Flat request/response models.
- **Error handling**: `try/except` around JSON parsing and LLM calls. Fallback to sensible defaults (e.g., `["继续"]` for empty choices). Never bare `except: pass`.
- **Docstrings**: Sparse — only on public API methods (`to_public()`, `add_turn()`). Chinese docstrings OK.
- **Async**: `memory.py` uses async (LLM compression). `story.py` wraps async via `asyncio.run()`. CLI commands use `asyncio.run()`.
- **Singletons**: Module-level instances for `memory_manager`, `save_manager`, `game_state`, `knowledge_base`. Set via `_get_global_manager()` or direct instantiation.
- **Comments**: Chinese. `#` inline, `'''`/`"""` for multi-line TODOs. English docstrings on parser functions.
- **String formatting**: f-strings preferred.
- **No linter/formatter**: No ruff, black, flake8, mypy. Match existing style.

### TypeScript / React

- **Components**: Functional only, hooks only (`useState`). No class components.
- **Props**: Inline `interface Props` at top of file.
- **State**: Zustand store in `stores/gameStore.ts`. Single store: `create<Store>((set, get) => ({...}))`.
- **API calls**: All in `api/gameApi.ts`. Plain `fetch` with async/await. No axios.
- **TypeScript**: `strict: true`, `noUnusedLocals`, `noUnusedParameters`, `noFallthroughCasesInSwitch`.
- **Naming**: `PascalCase` components, `camelCase` functions/vars. Files: `PascalCase.tsx` components, `camelCase.ts` utilities.
- **CSS**: Pico CSS v2 base + custom in `index.css`. CSS variables in `:root`. Tailwind installed but unused — no utility classes in components. No CSS modules.
- **No linter**: No ESLint, no Prettier.

### Testing

- `pytest -v` (configured in `pyproject.toml`). `pytest.ini` sets `pythonpath = .`. `tests/conftest.py` adds repo root to `sys.path`.
- Test structure: `tests/server/` (models, routes, story), `tests/cli/` (config, render, main, api_client).
- **Known broken** (pre-existing, safe to ignore): `test_story_llm.py` (imports deleted function), `test_routes_llm.py`, 5 tests in `test_routes.py` (LLM client is None without API keys).

## Important Conventions

- **LLM response parsing**: Always use `_parse_llm_response()`. Never parse raw LLM output directly.
- **Skill filtering**: `prompts.py` only sends usable skills to LLM (MP sufficient + cooldown expired). Story validation re-checks at use time.
- **Memory system**: `MemoryManager` singleton. Call `set_llm_client()` before compression features.
- **RAG**: `GameKnowledgeBase` singleton via `get_knowledge_base()`. Pure Python BM25 — no numpy, jieba, sklearn, langchain.
- **API contract**: Frontend only sees `GameResponse` (never raw `GameSession`). Use `status.to_public()` to strip hidden fields (hallucination_events, sanity_traits, etc.).
- **Persistence**: One JSON per session (`saves/{session_id}.json`), overwritten. Never timestamped copies.
- **Prompt language**: All prompts Chinese. LLM instructions require JSON-only output with specific schema.
- **Function abstraction**: Keep functions abstract and reusable.
- **No type suppression**: Never `as any`, `@ts-ignore`, `@ts-expect-error` (TS). Never `# type: ignore` (Python) unless necessary.
- **Pico CSS gotchas**: Pico v2 adds `padding: 0.75rem 1rem` to buttons, `margin-bottom: 1rem` to h1/p. Override explicitly in custom CSS. `#root` must use `height: auto; min-height: 100%` (not `height: 100%`) to prevent overflow clipping.
