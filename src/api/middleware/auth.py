"""API Key Authentication Middleware."""

from typing import Optional
from fastapi import Request, HTTPException, status, Depends
from fastapi.security import APIKeyHeader
from loguru import logger

from src.config.settings import settings


# API Key header name
API_KEY_HEADER = "X-API-Key"

# Dependency for API key verification
api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


async def get_api_key(api_key: Optional[str] = Depends(api_key_header)) -> Optional[str]:
    """
    Verify the API key from header.

    If auth is disabled (no API_KEYS configured), returns None (development mode).
    If auth is enabled, validates the provided key.
    """
    # Check if auth is enabled
    if not is_auth_enabled():
        return None  # Development mode - no auth required

    # Auth is enabled - require API key
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Missing {API_KEY_HEADER} header",
            headers={"WWW-Authenticate": API_KEY_HEADER},
        )

    # Get valid API keys from settings
    valid_keys = get_valid_api_keys()

    if api_key not in valid_keys:
        logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key",
        )

    return api_key


def get_valid_api_keys() -> set:
    """Get valid API keys from settings."""
    keys_str = getattr(settings, 'API_KEYS', "") or ""
    if not keys_str:
        # Default: allow any key in development mode
        # In production, this should be set in settings
        return {"dev-key-change-in-production"}

    # Split by comma and strip whitespace
    return {key.strip() for key in keys_str.split(",") if key.strip()}


def is_auth_enabled() -> bool:
    """Check if authentication is enabled."""
    keys_str = getattr(settings, 'API_KEYS', "") or ""
    # Disable auth if no keys configured (development mode)
    return bool(keys_str)


class AuthMiddleware:
    """Optional auth middleware for route protection."""

    EXCLUDED_PATHS = {"/", "/health", "/docs", "/openapi.json", "/redoc"}

    @classmethod
    def should_require_auth(cls, path: str) -> bool:
        """Check if path requires authentication."""
        # Always allow health check and docs
        if path in cls.EXCLUDED_PATHS:
            return False
        if path.startswith("/docs") or path.startswith("/openapi") or path.startswith("/redoc"):
            return False
        return is_auth_enabled()