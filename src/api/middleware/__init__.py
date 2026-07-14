"""API middleware components."""

from src.api.middleware.task_storage import task_storage, TaskStorage
from src.api.middleware.auth import get_api_key, is_auth_enabled
from src.api.middleware.rate_limit import rate_limiter, rate_limit_middleware
from src.api.middleware.logging import setup_middleware, RequestLoggingMiddleware
from src.api.middleware.circuit_breaker import (
    circuit_breakers,
    get_circuit_breaker,
    get_circuit_status,
    CircuitState
)
from src.api.middleware.cache import search_cache, SearchCache
from src.api.middleware.websocket import manager, progress_tracker, ConnectionManager

__all__ = [
    "task_storage", "TaskStorage",
    "get_api_key", "is_auth_enabled",
    "rate_limiter", "rate_limit_middleware",
    "setup_middleware", "RequestLoggingMiddleware",
    "circuit_breakers", "get_circuit_breaker", "get_circuit_status", "CircuitState",
    "search_cache", "SearchCache",
    "manager", "progress_tracker", "ConnectionManager"
]