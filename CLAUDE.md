# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Research & Synthesis Agent** built with LangGraph/LangChain. Given a topic, it searches the web, gathers sources, drafts an outline, and writes a comprehensive report in multiple formats (Markdown, HTML, PDF, JSON).

## Architecture

The system uses a **multi-agent pipeline** with LangGraph:

```
Memory → Planner → Researcher → Synthesizer → Writer → Editor → Publisher
```

Each agent is a node in the StateGraph:

- **Memory Agent** (`src/agents/memory_agent.py`): Retrieves relevant previous reports from FAISS vector store
- **Planner Agent** (`src/agents/planner.py`): Creates research plan with main areas, questions, and search strategy
- **Researcher Agent** (`src/agents/researcher.py`): Searches web using configurable provider (Tavily/DuckDuckGo/Serper), optionally fetches full article content
- **Synthesizer Agent** (`src/agents/synthesizer.py`): Evaluates source credibility, extracts key takeaways, synthesizes into structured notes
- **Writer Agent** (`src/agents/writer.py`): Writes professional report from synthesized notes
- **Editor Agent** (`src/agents/editor.py`): Reviews against style guide (default/newsletter/academic), accepts optional human feedback
- **Publisher Agent** (`src/agents/publisher.py`): Outputs final report as Markdown, HTML, PDF, JSON; saves to memory

## Running the Agent

```bash
# Run the main pipeline
python main.py

# Run the API server (required for frontend)
python run_api.py

# Run the frontend (in separate terminal)
cd frontend
npm install
npm run dev
```

The workflow accepts state with these optional parameters:

```python
state = {
    "topic": "AI developments this week",
    "style_guide": "default",      # Options: "default", "newsletter", "academic"
    "fetch_full_content": True,   # Fetch full article content
    "search_provider": "tavily",  # Options: "tavily", "duckduckgo", "serper"
}
```

## Configuration

Environment variables in `.env`:

```
OLLAMA_MODEL=gpt-oss:120b-cloud
OLLAMA_BASE_URL=http://localhost:11434
TAVILY_API_KEY=your_tavily_key

# Production middleware
REDIS_URL=redis://localhost:6379/0
API_KEYS=your-secret-key
RATE_LIMIT_PER_MINUTE=60
OUTPUT_FOLDER=outputs
DEFAULT_STYLE=default
DEFAULT_SEARCH_PROVIDER=tavily
```

## Key Files

### Backend
- **Workflow**: `src/graph/workflow.py` - LangGraph StateGraph definition
- **State Schema**: `src/models/state.py` - TypedDict for agent state
- **Prompts**: `src/prompts/prompts.py` - All agent prompts
- **Settings**: `src/config/settings.py` - Configuration + style guides
- **Memory**: `src/memory/faiss_memory.py` - FAISS vector store for report storage
- **Search**: `src/tools/web_search.py` - Multi-provider search (Tavily, DuckDuckGo, Serper)
- **Web Fetch**: `src/tools/web_fetch.py` - Full article content fetching
- **API**: `src/api/main.py` - FastAPI REST endpoints
- **Middleware**: `src/api/middleware/` - Task storage, auth, rate limiting

### Frontend
- **Frontend**: `frontend/` - React 19 + TypeScript + Vite + Tailwind
- **Entry**: `frontend/src/main.tsx` - React app entry point
- **Components**: `frontend/src/components/` - UI components (Header, ChatArea, ChatInput, etc.)
- **API Client**: `frontend/src/api/client.ts` - TypeScript API client

## Dependencies

Key packages (see `pyproject.toml`):
- `langgraph` - Multi-agent workflow orchestration
- `langchain`, `langchain-community`, `langchain-ollama` - LLM integration
- `faiss-cpu` - Vector store for memory
- `tavily-python` - Web search
- `weasyprint` - PDF generation
- `markdown2` - HTML conversion
- `beautifulsoup4` - Web scraping
- `sentence-transformers` - Embeddings for FAISS
- `redis` - Task storage and rate limiting (production)
- `asyncpg` - PostgreSQL database driver (production)

## Production Middleware

The API includes production-ready middleware in `src/api/middleware/`:

| Middleware | File | Description |
|------------|------|-------------|
| Task Storage | `task_storage.py` | Redis-backed task persistence with in-memory fallback |
| Authentication | `auth.py` | API key authentication (X-API-Key header) |
| Rate Limiting | `rate_limit.py` | 60 req/min with Redis support |
| Logging | `logging.py` | Request/response logging, compression, CORS |
| Circuit Breaker | `circuit_breaker.py` | Protects external APIs from cascade failures |
| Cache | `cache.py` | Search result caching with TTL |
| WebSocket | `websocket.py` | Real-time task progress updates |
| Security | `security.py` | Input sanitization (XSS prevention) |
| Database | `database.py` | PostgreSQL support (optional) |

## Project Status

### Completed Phases

✅ **Phase 1: Testing, Error Handling, Logging**
- Comprehensive test suite with 63 tests (pytest + pytest-asyncio)
- Custom exceptions in `src/utils/errors.py`
- Retry decorator with exponential backoff
- Structured logging with loguru in all agents

✅ **Phase 2: Input Validation & Environment**
- Pydantic models for workflow configuration (`src/models/schemas.py`)
- Environment variable validation on startup (`src/config/settings.py`)
- `.env.example` template

✅ **Phase 3: API & Interface**
- REST API Layer (FastAPI) - `src/api/main.py`
- CLI Interface (Click) - `src/cli/main.py`
- Web UI (Streamlit) - `src/web/main.py`
- Unified entry point in `main.py`

✅ **Phase 4: Frontend**
- React 19 + TypeScript + Vite frontend (`frontend/`)
- Dark theme with gold accents per DESIGN.md
- Chat-style interface for research topics
- Tasks panel for tracking research progress

### Bug Fixes Applied

✅ **Windows Asyncio Compatibility** (`run_api.py`)
- Added `asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())` to fix Windows-specific asyncio error

✅ **Output Path Configuration** (`src/agents/publisher.py`)
- Changed from hardcoded path to use `settings.output_path` for proper configuration

✅ **FAISS Index Path** (`src/memory/faiss_memory.py`)
- Changed from hardcoded path to use `settings.output_path` for proper configuration

✅ **Async Background Task** (`src/api/main.py`)
- Fixed `run_research_workflow` to use sync function instead of async - FastAPI's BackgroundTasks doesn't properly run async functions in the background

### Production Status: READY

The project is **production-ready** with the following infrastructure:

- Redis for task storage and caching
- API key authentication with X-API-Key header
- Rate limiting (60 req/min default)
- Circuit breaker for external API protection
- WebSocket for real-time updates
- Input sanitization for security
- PostgreSQL-ready (optional)
- Request/response logging with Gzip compression
- CORS enabled

### Future Phases

- Add user management system (PostgreSQL)
- Add scheduled/cron-based research tasks
- Add multi-language report support
- CI/CD pipeline setup

## Development Notes

- **LLM Model**: `gpt-oss:120b-cloud` (configured in `.env`)
- **Test Command**: `pytest tests/ -v`
- **All 63 tests passing**
- **Output folder**: Configured via `OUTPUT_FOLDER` in `.env`, defaults to `outputs` in project root
- **API Base URL**: `http://localhost:8000`
- **WebSocket URL**: `ws://localhost:8000/ws/{task_id}`