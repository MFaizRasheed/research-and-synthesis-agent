"""Request/Response Logging and Compression Middleware."""

import time
import uuid
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware as StarletteCORSMiddleware
from loguru import logger


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all API requests and responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate request ID for tracing
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id

        # Start timing
        start_time = time.time()

        # Log incoming request
        client_ip = request.client.host if request.client else "unknown"
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"- Client: {client_ip}"
        )

        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(f"[{request_id}] Error: {str(e)}")
            raise

        # Calculate duration
        duration = (time.time() - start_time) * 1000  # ms

        # Log response
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"- Status: {response.status_code} - Duration: {duration:.1f}ms"
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = f"{duration:.1f}ms"

        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to ensure unique request IDs."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Check if request already has ID (from upstream)
        request_id = request.headers.get("X-Request-ID")

        if not request_id:
            request_id = str(uuid.uuid4())

        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id

        return response


class CORSCiddleware(BaseHTTPMiddleware):
    """Custom CORS middleware for API access."""

    def __init__(
        self,
        app,
        allow_origins: list = None,
        allow_methods: list = None,
        allow_headers: list = None,
    ):
        super().__init__(app)
        self.allow_origins = allow_origins or ["*"]
        self.allow_methods = allow_methods or ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
        self.allow_headers = allow_headers or ["*"]

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Handle CORS preflight
        if request.method == "OPTIONS":
            response = Response()
            self._add_cors_headers(response)
            return response

        response = await call_next(request)
        self._add_cors_headers(response)
        return response

    def _add_cors_headers(self, response: Response):
        """Add CORS headers to response."""
        response.headers["Access-Control-Allow-Origin"] = ", ".join(self.allow_origins)
        response.headers["Access-Control-Allow-Methods"] = ", ".join(self.allow_methods)
        response.headers["Access-Control-Allow-Headers"] = ", ".join(self.allow_headers)
        response.headers["Access-Control-Max-Age"] = "3600"


def setup_middleware(app):
    """Setup all middleware for the FastAPI app."""
    from fastapi.middleware.gzip import GZipMiddleware

    # Add compression (files > 1000 bytes)
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # Add request logging
    app.add_middleware(RequestLoggingMiddleware)

    # Add CORS (configure for production)
    app.add_middleware(
        StarletteCORSMiddleware,
        allow_origins=["*"],  # Restrict in production
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    logger.info("Middleware configured: GZip, Logging, CORS")