# Research & Synthesis Agent - Interview Overview

## Project Overview

The **Research & Synthesis Agent** is an AI-powered multi-agent pipeline that takes any research topic, searches the web for relevant information, and produces comprehensive reports in multiple formats (Markdown, HTML, PDF, JSON).

**Technology Stack:**
- **Backend:** Python 3.11+, FastAPI, LangGraph, LangChain, Ollama
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS
- **Vector Store:** FAISS for semantic memory
- **Search Providers:** Tavily, DuckDuckGo, Serper

---

## Architecture

The system uses a **7-stage multi-agent pipeline** built with LangGraph:

```
Memory → Planner → Researcher → Synthesizer → Writer → Editor → Publisher
```

### Agent Pipeline

| Agent | Purpose | Key Responsibilities |
|-------|---------|----------------------|
| **Memory Agent** | Retrieve relevant previous reports | Uses FAISS vector store to find similar past research |
| **Planner Agent** | Create research strategy | Generates research plan with main areas, questions, search strategy |
| **Researcher Agent** | Search and gather information | Web search, optional full article fetching, research notes generation |
| **Synthesizer Agent** | Process and evaluate sources | Evaluates credibility, extracts key takeaways, synthesizes notes |
| **Writer Agent** | Generate draft report | Writes professional report in markdown format |
| **Editor Agent** | Polish and refine | Applies style guide, corrects errors, improves clarity |
| **Publisher Agent** | Output final report | Saves as Markdown, HTML, PDF, JSON; saves to memory |

---

## Key Features

### 1. Multi-Provider Web Search
- **Tavily** - Primary search provider (API key required)
- **DuckDuckGo** - Free, no API key needed
- **Serper** - Google Search API alternative

### 2. Multiple Output Formats
- **Markdown** - Raw text format
- **HTML** - Web-ready format
- **PDF** - Print-ready format (via WeasyPrint)
- **JSON** - Structured data for programmatic use

### 3. Style Guides
- **Default** - Professional, 800-1500 words
- **Newsletter** - Casual, engaging, 1000-2000 words with emoji
- **Academic** - Formal, 2000-4000 words with citations

### 4. Memory System
- FAISS vector store with sentence-transformers embeddings
- Semantic search for similar previous reports
- Automatic persistence to disk

### 5. Multiple Interfaces
- **REST API** - FastAPI on port 8000
- **React Frontend** - Vite dev server on port 5173
- **CLI** - Click-based command line
- **Streamlit Web UI** - Alternative web interface

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint with API info |
| `/health` | GET | Health check |
| `/research` | POST | Start new research task |
| `/research/{task_id}` | GET | Get task status |
| `/research/{task_id}/result` | GET | Get task results |
| `/research/{task_id}/feedback` | POST | Provide editor feedback |

### Example Usage

```bash
# Start research
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI developments this week", "style_guide": "default"}'

# Check status
curl http://localhost:8000/research/{task_id}

# Get results
curl http://localhost:8000/research/{task_id}/result
```

---

## Code Structure

```
src/
├── agents/           # 7 agent implementations
│   ├── memory_agent.py
│   ├── planner.py
│   ├── researcher.py
│   ├── synthesizer.py
│   ├── writer.py
│   ├── editor.py
│   └── publisher.py
├── api/              # FastAPI REST API
├── cli/              # Click CLI interface
├── config/           # Settings & LLM config
├── graph/            # LangGraph workflow
├── memory/           # FAISS vector store
├── models/           # Pydantic schemas & state
├── prompts/          # Agent prompts
├── tools/            # Web search & fetch
└── utils/            # Error handling, validation, logging
frontend/
├── src/
│   ├── components/   # React components
│   │   ├── Header.tsx
│   │   ├── ChatArea.tsx
│   │   ├── ChatInput.tsx
│   │   ├── EmptyState.tsx
│   │   ├── ErrorBanner.tsx
│   │   └── TasksPanel.tsx
│   ├── api/          # TypeScript API client
│   ├── App.tsx       # Main component
│   └── main.tsx     # Entry point
└── vite.config.ts    # Vite config with proxy
```

---

## Key Technical Decisions

### 1. LangGraph for Orchestration
- **Why:** Provides structured state management, retry logic, and clear pipeline flow
- **Benefit:** Each agent is independent and can be tested separately

### 2. FAISS for Memory
- **Why:** Efficient similarity search for semantic retrieval
- **Trade-off:** No built-in delete/update (not a full database)

### 3. Retry with Exponential Backoff
- **Implementation:** Custom `@retry_with_backoff` decorator
- **Usage:** All LLM calls and external API calls

### 4. Multiple Search Providers
- **Why:** Reliability and flexibility (fallback if one fails)
- **Implementation:** Protocol-based provider registry

### 5. Background Tasks for Long-Running Research
- **Why:** FastAPI doesn't run async functions properly in BackgroundTasks
- **Solution:** Use sync wrapper function for background execution

---

## Error Handling

- **Custom Exceptions** (`src/utils/errors.py`):
  - `SearchError` - Search failures
  - `ValidationError` - Input validation failures
  - `MemoryError` - Memory operations

- **Retry Decorator** with exponential backoff
- **Graceful Degradation** - Empty results instead of crashes

---

## Production Infrastructure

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

### Production Environment Variables

```env
# Redis (recommended for production)
REDIS_URL=redis://localhost:6379/0

# API Authentication (comma-separated keys)
API_KEYS=key1,key2,key3

# Rate limiting
RATE_LIMIT_PER_MINUTE=60

# PostgreSQL (optional)
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=research_agent
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /research | Create research task |
| GET | /research/{task_id} | Get task status |
| GET | /research/{task_id}/result | Get task results |
| GET | /health | Health check with service status |
| GET | /api/versions | API versions |
| WS | /ws/{task_id} | Real-time updates |

---

## Testing

- **63 tests** across multiple test files
- **Coverage:** Agents, validation, settings, models, web search/fetch
- **Framework:** pytest + pytest-asyncio

---

## Configuration

Environment variables in `.env`:

| Variable | Required | Description |
|----------|----------|-------------|
| `OLLAMA_MODEL` | Yes | LLM model name |
| `OLLAMA_BASE_URL` | Yes | Ollama API URL |
| `TAVILY_API_KEY` | Yes | Tavily search API key |
| `OUTPUT_FOLDER` | Yes | Output directory |
| `DEFAULT_STYLE` | No | Default style (default/newsletter/academic) |
| `DEFAULT_SEARCH_PROVIDER` | No | Default search provider |
| `SERPER_API_KEY` | No | Serper API key |

---

## Running the Project

### Backend:
```bash
cd D:\Projects\research-and-synthesis-agent
.venv\Scripts\python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

### Frontend:
```bash
cd frontend
npm run dev
```

### Access:
- Frontend: http://localhost:5173
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Potential Interview Questions & Answers

### Q1: How does the multi-agent pipeline work?
**A:** The pipeline is built with LangGraph's StateGraph. Each agent is a node that processes the state and passes it to the next node. The flow is: Memory → Planner → Researcher → Synthesizer → Writer → Editor → Publisher → END.

### Q2: How do you handle failures in the pipeline?
**A:** Each agent has fallback logic - if the LLM fails, it returns a basic default. There's also retry logic with exponential backoff for external calls (search, fetch). Errors are logged but don't crash the entire pipeline.

### Q3: Why use multiple search providers?
**A:** Different providers have different strengths. Tavily is good for AI/tech topics, DuckDuckGo is free, Serper provides Google results. Having a registry allows easy swapping and fallback.

### Q4: How does the memory system work?
**A:** FAISS vector store with sentence-transformers embeddings. When a new research task starts, the Memory Agent retrieves top-k similar previous reports based on semantic similarity. These are passed to the Planner and Researcher as context.

### Q5: What's the difference between the three style guides?
- **Default:** Professional tone, 800-1500 words, standard structure
- **Newsletter:** Casual with emojis, 1000-2000 words, newsletter structure
- **Academic:** Formal with citations, 2000-4000 words, academic structure

### Q6: How do you ensure the report quality?
**A:** Three layers:
1. Synthesizer filters low-quality sources
2. Writer generates structured content
3. Editor applies style guide and catches errors

### Q7: Why FastAPI for the backend?
**A:** FastAPI provides automatic OpenAPI documentation, Pydantic validation, async support, and easy integration with LangChain.

### Q8: How does the frontend communicate with the backend?
**A:** The frontend uses Vite's proxy feature to forward `/api/*` requests to port 8000. It polls for task status and updates the UI in real-time.

### Q9: What are the main challenges you faced?
- **Windows asyncio:** Required `asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())`
- **Background tasks:** FastAPI's BackgroundTasks doesn't properly run async functions - solved with sync wrapper
- **Missing icon:** `MessageSquareSearch` doesn't exist in lucide-react - replaced with `Search`

### Q10: What would you improve for production?
- Replace in-memory task storage with Redis
- Add rate limiting
- Add more comprehensive error recovery
- Use a proper database for memory (ChromaDB or PostgreSQL with pgvector)
- Add authentication
- Add task cancellation

---

## Summary

This project demonstrates:
- **Multi-agent AI systems** orchestration with LangGraph
- **Full-stack development** (Python backend + React frontend)
- **API design** with FastAPI
- **Vector search** with FAISS
- **Web scraping** and search integration
- **Error handling** and retry logic
- **Clean architecture** with separation of concerns

It's a complete, working AI application that showcases modern MLOps and full-stack development skills.