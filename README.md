# Research & Synthesis Agent

A multi-agent AI research system built with LangGraph that searches the web, gathers sources, and generates comprehensive reports in multiple formats (Markdown, HTML, PDF, JSON).

## Features

- **Multi-Agent Pipeline**: Memory → Planner → Researcher → Synthesizer → Writer → Editor → Publisher
- **Multiple Search Providers**: Tavily, DuckDuckGo, Serper
- **Multiple Output Formats**: Markdown, HTML, PDF, JSON
- **Style Guides**: Default, Newsletter, Academic
- **FAISS Memory**: Stores and retrieves past reports

## Production-Ready Infrastructure

- Redis task storage and caching
- API key authentication
- Rate limiting (60 req/min)
- Circuit breaker for external APIs
- WebSocket real-time updates
- Input sanitization
- PostgreSQL-ready

## Quick Start

```bash
# Install dependencies
uv pip install -e .

# Run the API server
python run_api.py

# Or run directly
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

## Configuration

Create a `.env` file:

```env
OLLAMA_MODEL=gpt-oss:120b-cloud
OLLAMA_BASE_URL=http://localhost:11434
TAVILY_API_KEY=your_tavily_key
OUTPUT_FOLDER=outputs
```

### Production Options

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

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /research | Create research task |
| GET | /research/{task_id} | Get task status |
| GET | /research/{task_id}/result | Get task results |
| GET | /health | Health check |
| GET | /api/versions | API versions |
| WS | /ws/{task_id} | Real-time updates |

### Example Usage

```bash
# Create research task
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "AI developments this week",
    "style_guide": "default",
    "search_provider": "tavily"
  }'

# Check status
curl http://localhost:8000/research/{task_id}

# WebSocket for real-time updates
ws://localhost:8000/ws/{task_id}
```

## Architecture

```
User → API → Memory Agent → Planner → Researcher → Synthesizer → Writer → Editor → Publisher → Output
```

### Agents

- **Memory Agent**: Retrieves relevant previous reports from FAISS
- **Planner Agent**: Creates research plan with search strategy
- **Researcher Agent**: Searches web using configurable provider
- **Synthesizer Agent**: Evaluates source credibility, extracts key takeaways
- **Writer Agent**: Writes professional report
- **Editor Agent**: Reviews against style guide
- **Publisher Agent**: Outputs final report in multiple formats

## Frontend

```bash
cd frontend
npm install
npm run dev
```

## Testing

```bash
pytest tests/ -v
```

## License

MIT