# AI Text Adventure

[中文](./README.md)

An AI-driven text adventure game with Japanese fantasy Cthulhu mythos style.

Each playthrough generates a unique chapter theme, featuring 8 character classes, skill upgrades, item collection, and a sanity system.

## Tech Stack

- **Backend**: Python 3.10+ / FastAPI / Uvicorn
- **Frontend**: React 18 / TypeScript / Vite / Pico CSS
- **CLI**: Typer / Rich
- **LLM**: Supports GLM / OpenRouter / MiniMax (switch via environment variables)

## Quick Start

### 1. Environment Variables

```bash
cp .env.example .env
```

Edit `.env`:

```
LLM_PROVIDER=glm          # openrouter / minimax / glm
API_KEY=your_key
BASE_URL=https://open.bigmodel.cn/api/paas/v4
MODEL=glm-4.7
TEMPERATURE=0.7
MAX_TOKENS=500
```

### 2. Start Backend

```bash
pip install -r requirements.txt
python -m server.main
```

Server runs at `http://localhost:8000`

### 3. Start Frontend

```bash
cd web
npm install
npm run dev
```

Dev server runs at `http://localhost:3000`, proxying `/api` requests to the backend.

### 4. CLI Client (Optional)

```bash
pip install -e .
ai-game start --username alice
```

## Features

- **8 Character Classes**: Warrior, Mage, Priest, Summoner, Mechanic, Orc, Necromancer, Shadow Hunter
- **Random Chapters**: Each playthrough generates a unique chapter theme and story outline via LLM
- **Skill System**: 3-4 starting skills, chapter rewards upgrade skills (reduce MP cost and cooldown), cooldown mechanics
- **Item System**: Items specified via JSON fields in LLM responses, 3-turn acquisition cooldown to prevent duplicates
- **Sanity System**: Sanity damage accumulates through the story, triggering different effects
- **4-Layer Memory**: Immediate (8 messages) → Scene (summaries) → Long-term (events/relationships/facts) → RAG Knowledge Base (BM25)
- **Multiple Endings**: Death, madness, or victory

## Project Structure

```
├── server/                 # Python backend
│   ├── main.py             # FastAPI entry point
│   ├── api/routes.py       # API endpoints
│   ├── models/game.py      # Pydantic data models
│   ├── game/
│   │   ├── story.py        # Core: LLM story generation, response parsing
│   │   ├── memory.py       # 3-layer memory + async compression
│   │   ├── knowledge.py    # BM25 RAG retriever (pure Python)
│   │   ├── persistence.py  # Save/load management
│   │   ├── sanity.py       # Sanity system
│   │   ├── state.py        # In-memory session manager
│   │   └── text_parsers.py # Regex parsers
│   └── llm/
│       ├── provider.py     # LLM factory (env-based dispatch)
│       └── prompts.py      # Prompt templates
├── client/cli/             # Typer CLI client
├── web/                    # React frontend
│   └── src/
│       ├── App.tsx
│       ├── components/
│       ├── stores/
│       └── index.css
├── tests/                  # pytest tests
├── docs/
│   └── api.md              # API documentation
└── .env.example
```

## Testing

```bash
# All tests
python -m pytest -v

# Single file
python -m pytest tests/server/test_models.py -v

# Single test
python -m pytest tests/server/test_parsers.py::test_parse_skill_markers_raw_llm_output_format -v

# Skip known broken tests
python -m pytest --ignore=tests/server/test_story_llm.py --ignore=tests/server/test_routes_llm.py
```

## API Documentation

- [API Docs](docs/api.md) — Complete request/response documentation
- Swagger: Visit `http://localhost:8000/docs` after starting the backend

## Build

```bash
# Frontend production build
cd web && npm run build
```

## License

MIT
