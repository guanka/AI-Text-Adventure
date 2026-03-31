# AI Game - AGENTS.md

## Project Overview

AI 驱动的日式玄幻克苏鲁风格文字冒险游戏。Python (FastAPI) 后端 + React (TypeScript) 前端。
包含法师/战士/牧师/召唤师等职业，4 层记忆架构（即时/场景/长期/RAG）。

**用中文思考和回答问题。**

## Build & Run Commands

### Backend (Python 3.10+)

```bash
# Install dependencies
pip install -r requirements.txt

# Run server (port 8000)
python -m server.main

# Run all tests
python -m pytest

# Run a single test file
python -m pytest tests/server/test_models.py

# Run a single test function
python -m pytest tests/server/test_models.py::test_job_from_string -v

# Run tests in a directory
python -m pytest tests/server/ -v

# Compile check (no runtime)
python -c "import py_compile; [py_compile.compile(f, doraise=True) for f in ['server/models/game.py', 'server/game/story.py']]"
```

### Frontend (Node.js / Vite)

```bash
# Node path (system node is v12, too old)
export PATH="/home/guanka/code/ai/node-v22.14.0-linux-x64/bin:$PATH"

# Install dependencies
npm install --prefix web

# Dev server (port 3000, proxies /api to backend)
npm run dev --prefix web

# Type check + production build
npm run build --prefix web

# Type check only
npx tsc --noEmit --project web/tsconfig.json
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
  api/routes.py          # FastAPI endpoints (/api/game/*)
  models/game.py         # Pydantic models (GameSession, GameStatus, etc.)
  game/
    story.py             # Core: LLM story generation, response parsing, memory integration
    memory.py            # 3-layer memory manager (immediate/scene/long-term)
    knowledge.py         # BM25 RAG retriever (pure Python, zero external deps)
    knowledge_data.py    # Static game knowledge entries (28 items)
    persistence.py       # Save/load (saves/{session_id}.json, overwrite)
    sanity.py            # Sanity system, triggers, trait accumulation
    state.py             # In-memory session manager
  llm/
    provider.py          # LLM factory (OpenRouter/Minimax/GLM)
    glm.py               # GLM API client
    prompts.py           # Prompt templates, message builders

web/src/
  App.tsx                # Root component, routing (start/game/session views)
  api/gameApi.ts         # API client (startGame, sendAction, listSaves, loadSave)
  stores/gameStore.ts    # Zustand store (gameState, isLoading, error)
  components/
    StatusBar.tsx        # HP bar, job, level
    StoryPanel.tsx       # Story narrative display
    ChoicePanel.tsx      # Choice buttons + free text input
    StartScreen.tsx      # Game start, job selection
    SessionList.tsx      # Save/load list
  index.css              # Global styles (Pico CSS + custom, CSS variables)
```

### Key Data Flow

1. `POST /api/game/start` → `generate_opening_story_llm()` → LLM → `GameResponse`
2. `POST /api/game/action` → `process_command_llm()` → memory check → RAG search → LLM → `GameResponse`
3. Prompt construction order: System → Status → Chapter outline → Long memory → Scene memory → RAG → Immediate messages → User input
4. `_parse_llm_response()` handles: pure JSON, markdown code block JSON, narrative + embedded JSON. Returns `(story, choices, status_update)`.

## Code Style Guidelines

### Python

- **Imports**: stdlib → third-party → local (no blank line enforcement, but grouped logically)
- **Type annotations**: Used on function signatures, Pydantic model fields. `from typing import Optional, List, Dict, Tuple`
- **Naming**: `snake_case` for functions/variables, `PascalCase` for classes, `UPPER_SNAKE` for constants
- **Pydantic models**: Always inherit `BaseModel`. Use `Field(default_factory=...)` for mutable defaults. Keep request/response models flat.
- **Error handling**: `try/except` around JSON parsing and LLM calls. Fallback to sensible defaults (e.g., `["继续"]` for empty choices). Never use bare `except: pass` in production paths.
- **Docstrings**: Sparse. Only on public API methods (`to_public()`, `add_turn()`, etc.). Chinese docstrings are fine.
- **Async**: Only `memory.py` uses async (LLM calls for compression). `story.py` wraps async calls with `asyncio.run()`.
- **Singletons**: Module-level instances for `memory_manager`, `save_manager`, `game_state`, `knowledge_base`. Set via `_get_global_manager()` or direct instantiation.
- **Comments**: Chinese comments. Use `#` for inline, `'''` or `"""` for multi-line TODO blocks.
- **String formatting**: f-strings preferred.
- **No linter/formatter configured**: No ruff, black, flake8, mypy. Keep consistent with existing style.

### TypeScript / React

- **Components**: Functional components only, no class components. Hooks only (`useState`).
- **Props**: Inline `interface Props` at top of file, no separate types file for component props.
- **State management**: Zustand store in `stores/gameStore.ts`. Single store, `create<Store>((set, get) => ({...}))`.
- **API calls**: All in `api/gameApi.ts`. Plain `fetch` with async/await. No axios.
- **TypeScript**: `strict: true`, `noUnusedLocals`, `noUnusedParameters`. Interfaces for API types in `gameApi.ts`.
- **Naming**: `PascalCase` for components, `camelCase` for functions/variables. File names: `PascalCase.tsx` for components, `camelCase.ts` for utilities.
- **CSS**: Pico CSS as base (`@import "@picocss/pico/css/pico.min.css"`). Custom styles in `index.css` with CSS variables (`:root`). No Tailwind utility classes in components (Tailwind is installed but unused in practice). No CSS modules.
- **No linter configured**: No ESLint, no Prettier.

### Testing

- `pytest` with `-v` flag (set in pyproject.toml). Test paths: `tests/`.
- `tests/conftest.py` adds repo root to `sys.path`.
- `tests/server/conftest.py` for shared server fixtures.
- Test files: `test_models.py` (unit), `test_routes.py` (API unit), `test_story.py` (story logic), `test_story_llm.py` (LLM integration — currently broken, imports deleted function).
- **Known broken**: `tests/server/test_story_llm.py` imports `process_choice_llm` which was deleted.

## Important Conventions

- **LLM response parsing**: Always use `_parse_llm_response()` which handles multiple formats. Never parse raw LLM output directly.
- **Memory system**: `MemoryManager` is a module-level singleton. Call `set_llm_client()` before using compression features.
- **RAG**: `GameKnowledgeBase` is a singleton via `get_knowledge_base()`. Pure Python BM25, zero new dependencies (no numpy, jieba, sklearn, langchain).
- **API contract**: Frontend only sees `GameResponse` (never raw `GameSession`). Use `status.to_public()` to strip hidden fields.
- **Persistence**: One JSON file per session (`saves/{session_id}.json`), overwritten on save. Never create timestamped copies.
- **Prompt language**: All prompts in Chinese. LLM instructions require JSON-only output with specific schema.
- **Function abstraction**: Keep functions abstract and reusable (per project requirement).
- **No type suppression**: Never use `as any`, `@ts-ignore`, `@ts-expect-error` in TypeScript. Never use `# type: ignore` in Python unless absolutely necessary.
