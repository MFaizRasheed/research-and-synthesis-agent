"""FastAPI REST API for the Research & Synthesis Agent."""

import uuid
from enum import Enum
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks, status, Depends, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from loguru import logger

from src.graph.workflow import workflow
from src.utils.validation import validate_workflow_input
from src.config.settings import settings
from src.api.middleware.auth import get_api_key
from src.api.middleware.websocket import manager, websocket_endpoint, progress_tracker
from src.api.middleware.security import sanitize_topic_max_length
from src.api.versioning import list_api_versions


# ============ Enums ============

class StyleGuide(str, Enum):
    """Available style guides."""
    DEFAULT = "default"
    NEWSLETTER = "newsletter"
    ACADEMIC = "academic"


class SearchProvider(str, Enum):
    """Available search providers."""
    TAVILY = "tavily"
    DUCKDUCKGO = "duckduckgo"
    SERPER = "serper"


# ============ Request Models ============

class ResearchRequest(BaseModel):
    """Request model for starting a research task."""
    topic: str = Field(..., min_length=1, max_length=500, description="Research topic")
    style_guide: StyleGuide = Field(default=StyleGuide.DEFAULT, description="Style guide name")
    fetch_full_content: bool = Field(default=False, description="Whether to fetch full article content")
    search_provider: SearchProvider = Field(default=SearchProvider.TAVILY, description="Search provider name")

    class Config:
        use_enum_values = True


class FeedbackRequest(BaseModel):
    """Request model for providing editor feedback."""
    feedback: str = Field(..., min_length=1, description="Editor feedback for revision")


# ============ Response Models ============

class ResearchResponse(BaseModel):
    """Response model for research task creation."""
    task_id: str
    status: str
    message: str
    created_at: datetime


class ResearchStatus(BaseModel):
    """Response model for research task status."""
    task_id: str
    status: str  # pending, running, completed, failed
    topic: str
    style_guide: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


class ResearchResult(BaseModel):
    """Response model for research task results."""
    task_id: str
    status: str
    topic: str
    style_guide: str
    created_at: datetime
    completed_at: Optional[datetime] = None

    # Output files
    markdown_path: Optional[str] = None
    html_path: Optional[str] = None
    pdf_path: Optional[str] = None
    json_path: Optional[str] = None

    # Report content
    final_report: Optional[str] = None
    research_plan: Optional[str] = None
    search_results_count: Optional[int] = None
    error: Optional[str] = None


# ============ Task Storage ============

from src.api.middleware.task_storage import task_storage


# ============ FastAPI App ============

from src.api.middleware.logging import setup_middleware

app = FastAPI(
    title="Research & Synthesis Agent API",
    description="Multi-agent pipeline that produces comprehensive reports from a topic",
    version="0.1.0",
)

# Setup middleware
setup_middleware(app)


# ============ API Endpoints ============

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Research & Synthesis Agent",
        "version": "0.1.0",
        "description": "Multi-agent pipeline for research and report generation",
        "endpoints": {
            "POST /research": "Start a new research task",
            "GET /research/{task_id}": "Get research task status",
            "GET /research/{task_id}/result": "Get research task results",
            "POST /research/{task_id}/feedback": "Provide feedback to editor (if needed)",
            "GET /health": "Health check",
            "GET /api/versions": "List available API versions",
        }
    }


@app.get("/api/versions", tags=["API"])
async def get_api_versions():
    """List available API versions."""
    return list_api_versions()


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint with system status."""
    # Check Redis connection
    redis_status = "disconnected"
    try:
        from src.api.middleware.task_storage import task_storage
        if task_storage._client and task_storage._use_redis():
            redis_status = "connected"
        else:
            redis_status = "fallback (in-memory)"
    except:
        redis_status = "not configured"

    # Check authentication
    auth_enabled = False
    try:
        from src.api.middleware.auth import is_auth_enabled
        auth_enabled = is_auth_enabled()
    except:
        pass

    # Check circuit breakers
    circuit_status = {}
    try:
        from src.api.middleware.circuit_breaker import get_circuit_status
        circuit_status = get_circuit_status()
    except:
        pass

    # Check cache stats
    cache_stats = {}
    try:
        from src.api.middleware.cache import search_cache
        cache_stats = search_cache.get_stats()
    except:
        pass

    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "redis": redis_status,
            "auth": "enabled" if auth_enabled else "disabled (development)",
        },
        "circuit_breakers": circuit_status,
        "cache": cache_stats,
        "version": "0.1.0",
    }


# ============ WebSocket Endpoints ============

@app.websocket("/ws/{task_id}")
async def websocket_task_updates(websocket: WebSocket, task_id: str):
    """
    WebSocket endpoint for real-time task updates.

    Connect with:
        const ws = new WebSocket('ws://localhost:8000/ws/task-id');

    Messages received:
        {"type": "progress", "task_id": "...", "data": {...}}
        {"type": "status_change", "task_id": "...", "data": {"status": "running"}}
    """
    await websocket_endpoint(websocket, task_id)


@app.websocket("/ws")
async def websocket_broadcast(websocket: WebSocket):
    """WebSocket endpoint for general updates (no specific task)."""
    await websocket_endpoint(websocket, None)


# ============ Research Endpoints ============

@app.post("/research", response_model=ResearchResponse, tags=["Research"])
async def create_research_task(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(get_api_key),
):
    """
    Start a new research task.

    Returns a task_id that can be used to check status and retrieve results.
    """
    # Sanitize topic input for security
    safe_topic = sanitize_topic_max_length(request.topic)

    # Generate unique task ID
    task_id = str(uuid.uuid4())

    # Initialize task in storage
    task_storage.create_task(task_id, {
        "status": "pending",
        "topic": safe_topic,
        "style_guide": request.style_guide,
        "fetch_full_content": request.fetch_full_content,
        "search_provider": request.search_provider,
        "created_at": datetime.utcnow(),
        "result": None,
        "error": None,
    })

    # Schedule background task
    background_tasks.add_task(run_research_workflow, task_id, request)

    logger.info(f"Created research task {task_id} for topic: {safe_topic}")

    return ResearchResponse(
        task_id=task_id,
        status="pending",
        message="Research task started. Use /research/{task_id} to check status.",
        created_at=datetime.utcnow(),
    )


@app.get("/research/{task_id}", response_model=ResearchStatus, tags=["Research"])
async def get_research_status(task_id: str, api_key: str = Depends(get_api_key)):
    """Get the status of a research task."""
    task = task_storage.get_task(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )

    return ResearchStatus(
        task_id=task_id,
        status=task["status"],
        topic=task["topic"],
        style_guide=task["style_guide"],
        created_at=task["created_at"],
        completed_at=task.get("completed_at"),
        error=task.get("error"),
    )


@app.get("/research/{task_id}/result", response_model=ResearchResult, tags=["Research"])
async def get_research_result(task_id: str, api_key: str = Depends(get_api_key)):
    """Get the full results of a research task."""
    task = task_storage.get_task(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )

    if task["status"] == "pending":
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail="Task is still pending",
        )

    if task["status"] == "running":
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail="Task is still running",
        )

    if task["status"] == "failed":
        return ResearchResult(
            task_id=task_id,
            status="failed",
            topic=task["topic"],
            style_guide=task["style_guide"],
            created_at=task["created_at"],
            completed_at=task.get("completed_at"),
            error=task.get("error"),
        )

    # Return successful result
    result = task.get("result", {})

    return ResearchResult(
        task_id=task_id,
        status="completed",
        topic=task["topic"],
        style_guide=task["style_guide"],
        created_at=task["created_at"],
        completed_at=task.get("completed_at"),
        markdown_path=result.get("markdown_path"),
        html_path=result.get("html_path"),
        pdf_path=result.get("pdf_path"),
        json_path=result.get("json_path"),
        final_report=result.get("final_report"),
        research_plan=result.get("research_plan"),
        search_results_count=len(result.get("search_results", [])),
    )


# ============ Background Task ============

async def _publish_progress(task_id: str, stage: str, message: str = None):
    """Publish progress update via WebSocket."""
    try:
        await progress_tracker.publish_status_change(
            task_id,
            stage,
            message
        )
    except Exception as e:
        logger.warning(f"Failed to publish progress: {e}")


def run_research_workflow(task_id: str, request: ResearchRequest):
    """Run the research workflow in the background."""
    import asyncio

    # Update status to running
    task_storage.update_task(task_id, {"status": "running"})

    # Publish initial progress
    try:
        asyncio.get_event_loop().run_until_complete(
            _publish_progress(task_id, "running", "Task started")
        )
    except:
        pass

    try:
        logger.info(f"Starting workflow for task {task_id}")

        # Publish planning stage
        try:
            asyncio.get_event_loop().run_until_complete(
                _publish_progress(task_id, "planning", "Creating research plan")
            )
        except:
            pass

        # Validate input
        validated_state = validate_workflow_input(
            request.topic,
            style_guide=request.style_guide,
            fetch_full_content=request.fetch_full_content,
            search_provider=request.search_provider,
        )

        # Add empty fields for workflow
        state = {
            **validated_state,
            "research_plan": "",
            "search_results": [],
            "fetched_articles": [],
            "research_notes": "",
            "synthesized_notes": "",
            "draft_report": "",
            "edited_report": "",
            "final_report": "",
            "markdown_path": "",
            "html_path": "",
            "pdf_path": "",
            "json_path": "",
            "memory_context": "",
        }

        # Publish research stage
        try:
            asyncio.get_event_loop().run_until_complete(
                _publish_progress(task_id, "researching", "Searching the web")
            )
        except:
            pass

        # Run the workflow
        result = workflow.invoke(state)

        # Publish completion stage
        try:
            asyncio.get_event_loop().run_until_complete(
                _publish_progress(task_id, "completed", "Report generated")
            )
        except:
            pass

        # Store result
        task_storage.update_task(task_id, {
            "status": "completed",
            "result": result,
            "completed_at": datetime.utcnow(),
        })

        logger.info(f"Task {task_id} completed successfully")

    except Exception as e:
        logger.error(f"Task {task_id} failed: {e}")

        # Publish failure
        try:
            asyncio.get_event_loop().run_until_complete(
                _publish_progress(task_id, "failed", str(e))
            )
        except:
            pass

        task_storage.update_task(task_id, {
            "status": "failed",
            "error": str(e),
            "completed_at": datetime.utcnow(),
        })


# ============ Main ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )