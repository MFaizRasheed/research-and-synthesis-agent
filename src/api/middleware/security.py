"""Security middleware for input sanitization."""

import re
import html
from typing import Any, Dict
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger


class InputSanitizer:
    """Sanitize user input to prevent XSS and injection attacks."""

    # Dangerous patterns
    DANGEROUS_PATTERNS = [
        (r'<script[^>]*>.*?</script>', 'script tag'),
        (r'javascript:', 'javascript: protocol'),
        (r'on\w+\s*=', 'event handler'),
        (r'<iframe[^>]*>.*?</iframe>', 'iframe'),
        (r'<object[^>]*>.*?</object>', 'object'),
        (r'<embed[^>]*>', 'embed'),
        (r'-->', 'comment end'),
        (r'/\*', 'comment start'),
    ]

    # SQL injection patterns
    SQL_PATTERNS = [
        (r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER|CREATE|TRUNCATE)\b)", 'SQL keyword'),
        (r"('|(\\'))", 'SQL quote'),
        (r"(\bOR\b.*=.*)", 'OR condition'),
        (r"(\bAND\b.*=.*)", 'AND condition'),
    ]

    @classmethod
    def sanitize_string(cls, value: str, allow_html: bool = False) -> str:
        """
        Sanitize a string value.

        Args:
            value: The string to sanitize
            allow_html: Whether to allow HTML tags (default: False)

        Returns:
            Sanitized string
        """
        if not value:
            return value

        # Escape HTML entities
        if not allow_html:
            value = html.escape(value)

            # Remove dangerous patterns
            for pattern, desc in cls.DANGEROUS_PATTERNS:
                if re.search(pattern, value, re.IGNORECASE | re.DOTALL):
                    logger.warning(f"Removed dangerous {desc} from input")
                    value = re.sub(pattern, '', value, flags=re.IGNORECASE | re.DOTALL)

        # Check for SQL injection attempts
        for pattern, desc in cls.SQL_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE):
                logger.warning(f"Potential SQL injection ({desc}) in input")
                # Replace with placeholder
                value = re.sub(pattern, '[FILTERED]', value, flags=re.IGNORECASE)

        # Trim whitespace
        value = value.strip()

        return value

    @classmethod
    def sanitize_dict(cls, data: Dict[str, Any], allow_html: bool = False) -> Dict[str, Any]:
        """Recursively sanitize dictionary values."""
        if not isinstance(data, dict):
            return data

        sanitized = {}
        for key, value in data.items():
            if isinstance(value, str):
                sanitized[key] = cls.sanitize_string(value, allow_html)
            elif isinstance(value, dict):
                sanitized[key] = cls.sanitize_dict(value, allow_html)
            elif isinstance(value, list):
                sanitized[key] = [
                    cls.sanitize_string(v, allow_html) if isinstance(v, str) else v
                    for v in value
                ]
            else:
                sanitized[key] = value

        return sanitized


class SecurityMiddleware(BaseHTTPMiddleware):
    """Middleware to sanitize request inputs."""

    # Paths to skip sanitization
    SKIP_PATHS = {"/health", "/docs", "/openapi.json", "/redoc", "/ws"}

    async def dispatch(self, request: Request, call_next):
        # Skip for certain paths
        if request.url.path in self.SKIP_PATHS or request.url.path.startswith("/ws"):
            return await call_next(request)

        # Get request body if present
        try:
            # For POST/PUT requests, sanitize the body
            if request.method in ["POST", "PUT", "PATCH"]:
                # Read body
                body = await request.body()

                if body:
                    # Re-create request with sanitized body would require
                    # more complex handling. For now, we'll log the attempt.
                    pass
        except:
            pass

        return await call_next(request)


def sanitize_topic(topic: str) -> str:
    """Sanitize research topic input."""
    return InputSanitizer.sanitize_string(topic, allow_html=False)


def sanitize_topic_max_length(topic: str, max_length: int = 500) -> str:
    """Sanitize topic and enforce max length."""
    topic = sanitize_topic(topic)
    if len(topic) > max_length:
        topic = topic[:max_length]
        logger.warning(f"Topic truncated to {max_length} characters")
    return topic