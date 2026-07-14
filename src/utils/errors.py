"""Error handling utilities and custom exceptions."""

import time
from functools import wraps
from typing import TypeVar, Callable, Any

from loguru import logger

T = TypeVar('T')


class AgentError(Exception):
    """Base exception for agent errors."""
    pass


class LLMError(AgentError):
    """Error during LLM call."""
    pass


class SearchError(AgentError):
    """Error during web search."""
    pass


class FetchError(AgentError):
    """Error during article fetch."""
    pass


class ValidationError(AgentError):
    """Error during input validation."""
    pass


def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    exponential_base: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator to retry function with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay between retries
        exponential_base: Base for exponential backoff
        exceptions: Tuple of exceptions to catch and retry
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e

                    if attempt < max_retries:
                        delay = min(base_delay * (exponential_base ** attempt), max_delay)
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries + 1}), "
                            f"retrying in {delay:.1f}s: {str(e)}"
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_retries + 1} attempts: {str(e)}"
                        )

            raise last_exception

        return wrapper
    return decorator


def safe_call(func: Callable[..., T], default: T = None, log_errors: bool = True) -> T:
    """
    Call function with error handling, returning default on failure.

    Args:
        func: Function to call
        default: Default value to return on error
        log_errors: Whether to log errors

    Returns:
        Function result or default value
    """
    try:
        return func()
    except Exception as e:
        if log_errors:
            logger.error(f"{func.__name__} failed: {str(e)}")
        return default