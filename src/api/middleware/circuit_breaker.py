"""Circuit Breaker for external API protection."""

import time
from typing import Dict, Callable, Any
from functools import wraps
from enum import Enum
from loguru import logger


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"         # Failing, reject calls
    HALF_OPEN = "half_open"  # Testing if service recovered


class CircuitBreaker:
    """Circuit breaker to prevent cascade failures."""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 30,
        success_threshold: int = 3,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.success_threshold = success_threshold

        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection."""
        if self.state == CircuitState.OPEN:
            # Check if enough time has passed to try again
            if time.time() - self.last_failure_time >= self.recovery_timeout:
                logger.info(f"Circuit breaker entering HALF_OPEN state")
                self.state = CircuitState.HALF_OPEN
            else:
                raise CircuitBreakerOpenError(
                    f"Circuit OPEN for {func.__name__}. Try again later."
                )

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0

        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                logger.info("Circuit breaker CLOSED after recovery")
                self.state = CircuitState.CLOSED
                self.success_count = 0

    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            logger.warning(f"Circuit breaker OPEN after {self.failure_count} failures")
            self.state = CircuitState.OPEN


class CircuitBreakerOpenError(Exception):
    """Raised when circuit breaker is open."""
    pass


# Global circuit breakers for external services
circuit_breakers: Dict[str, CircuitBreaker] = {
    "tavily": CircuitBreaker(failure_threshold=5, recovery_timeout=30),
    "duckduckgo": CircuitBreaker(failure_threshold=5, recovery_timeout=30),
    "serper": CircuitBreaker(failure_threshold=5, recovery_timeout=30),
    "ollama": CircuitBreaker(failure_threshold=3, recovery_timeout=60),
}


def get_circuit_breaker(service: str) -> CircuitBreaker:
    """Get circuit breaker for a service."""
    return circuit_breakers.get(service.lower())


def circuit_breaker_for(service: str):
    """Decorator to apply circuit breaker to a function."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            breaker = get_circuit_breaker(service)
            if not breaker:
                return func(*args, **kwargs)
            return breaker.call(func, *args, **kwargs)
        return wrapper
    return decorator


def get_circuit_status() -> Dict[str, str]:
    """Get status of all circuit breakers."""
    return {
        service: breaker.state.value
        for service, breaker in circuit_breakers.items()
    }