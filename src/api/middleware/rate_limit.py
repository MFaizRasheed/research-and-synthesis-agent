"""Rate Limiting Middleware for API protection."""

import time
from typing import Dict, Tuple, Optional
from fastapi import Request, HTTPException, status
from loguru import logger

from src.config.settings import settings


class RateLimiter:
    """Simple in-memory rate limiter with Redis support."""

    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.window_size = 60  # 1 minute window
        self._clients: Dict[str, list] = {}
        self._redis = None

    def _get_redis(self):
        """Lazy load Redis for distributed rate limiting."""
        if self._redis is None:
            try:
                import redis
                redis_url = getattr(settings, 'REDIS_URL', None) or "redis://localhost:6379/0"
                self._redis = redis.from_url(redis_url, decode_responses=True)
            except Exception as e:
                logger.warning(f"Redis not available for rate limiting: {e}")
        return self._redis

    def _get_client_id(self, request: Request) -> str:
        """Get client identifier from request."""
        # Try to get API key as client ID (if available)
        api_key = request.headers.get("X-API-Key")
        if api_key:
            return f"key:{api_key}"

        # Fall back to IP address
        client_ip = request.client.host if request.client else "unknown"
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            client_ip = forwarded.split(",")[0].strip()
        return f"ip:{client_ip}"

    def _clean_old_requests(self, client_id: str) -> None:
        """Remove requests outside the time window."""
        if client_id not in self._clients:
            return

        current_time = time.time()
        self._clients[client_id] = [
            req_time for req_time in self._clients[client_id]
            if current_time - req_time < self.window_size
        ]

    def _is_rate_limited(self, client_id: str) -> Tuple[bool, int]:
        """
        Check if client is rate limited.

        Returns (is_limited, remaining_requests).
        """
        current_time = time.time()
        self._clean_old_requests(client_id)

        if client_id not in self._clients:
            self._clients[client_id] = []

        request_count = len(self._clients[client_id])
        remaining = max(0, self.requests_per_minute - request_count)

        if request_count >= self.requests_per_minute:
            return True, remaining

        # Add current request
        self._clients[client_id].append(current_time)
        return False, remaining - 1

    def check_rate_limit(self, request: Request) -> Dict[str, any]:
        """
        Check rate limit for request.

        Returns dict with rate limit info for headers.
        """
        client_id = self._get_client_id(request)

        # Try Redis first for distributed rate limiting
        redis_client = self._get_redis()
        if redis_client:
            try:
                key = f"rate_limit:{client_id}"
                current = redis_client.get(key)

                if current is None:
                    redis_client.setex(key, self.window_size, "1")
                    return {"limited": False, "remaining": self.requests_per_minute - 1}

                count = int(current)
                if count >= self.requests_per_minute:
                    return {"limited": True, "remaining": 0}

                redis_client.incr(key)
                return {"limited": False, "remaining": self.requests_per_minute - count - 1}
            except Exception as e:
                logger.warning(f"Redis rate limit error: {e}, falling back to memory")

        # Fall back to in-memory
        is_limited, remaining = self._is_rate_limited(client_id)
        return {"limited": is_limited, "remaining": remaining}


# Global rate limiter instance
rate_limiter = RateLimiter(requests_per_minute=60)


async def rate_limit_middleware(request: Request, call_next):
    """Middleware to enforce rate limiting."""
    # Skip rate limiting for health check and docs
    if request.url.path in ["/", "/health", "/docs", "/openapi.json", "/redoc"]:
        return await call_next(request)

    # Skip if auth not enabled (development mode)
    from src.api.middleware.auth import is_auth_enabled
    if not is_auth_enabled():
        return await call_next(request)

    result = rate_limiter.check_rate_limit(request)

    if result["limited"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later.",
            headers={
                "X-RateLimit-Remaining": "0",
                "Retry-After": "60"
            }
        )

    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(result["remaining"])
    return response