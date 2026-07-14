"""Redis-based task storage for production API."""

import json
from datetime import datetime
from typing import Optional, Dict, Any
from loguru import logger

# Redis client will be initialized lazily
_redis_client = None


def get_redis_client():
    """Get or initialize Redis client."""
    global _redis_client
    if _redis_client is None:
        try:
            import redis
            from src.config.settings import settings

            # Try to get Redis URL from environment or use default
            redis_url = getattr(settings, 'REDIS_URL', None) or "redis://localhost:6379/0"
            _redis_client = redis.from_url(redis_url, decode_responses=True)
            logger.info(f"Redis connected: {redis_url}")
        except ImportError:
            logger.warning("redis package not installed. Install: pip install redis")
            return None
        except Exception as e:
            logger.warning(f"Could not connect to Redis: {e}. Using in-memory fallback.")
            return None
    return _redis_client


class TaskStorage:
    """Redis-backed task storage with in-memory fallback."""

    TASK_PREFIX = "research_task:"
    TASK_LIST_KEY = "research_tasks:index"

    def __init__(self):
        self._client = get_redis_client()
        self._fallback: Dict[str, Dict[str, Any]] = {}

    def _use_redis(self) -> bool:
        """Check if Redis is available."""
        if self._client is None:
            return False
        try:
            self._client.ping()
            return True
        except:
            return False

    def create_task(self, task_id: str, data: Dict[str, Any]) -> None:
        """Store a new task."""
        data["task_id"] = task_id
        data["created_at"] = data.get("created_at", datetime.utcnow()).isoformat()

        if self._use_redis():
            try:
                self._client.set(
                    f"{self.TASK_PREFIX}{task_id}",
                    json.dumps(data),
                    ex=86400 * 7  # 7 days TTL
                )
                # Add to index for listing
                self._client.sadd(self.TASK_LIST_KEY, task_id)
                logger.info(f"Task {task_id} stored in Redis")
            except Exception as e:
                logger.error(f"Redis error storing task: {e}")
                self._fallback[task_id] = data
        else:
            self._fallback[task_id] = data
            logger.info(f"Task {task_id} stored in memory (fallback)")

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a task by ID."""
        if self._use_redis():
            try:
                data = self._client.get(f"{self.TASK_PREFIX}{task_id}")
                if data:
                    return json.loads(data)
            except Exception as e:
                logger.error(f"Redis error getting task: {e}")

        return self._fallback.get(task_id)

    def update_task(self, task_id: str, updates: Dict[str, Any]) -> None:
        """Update task fields."""
        task = self.get_task(task_id)
        if task:
            task.update(updates)
            self.create_task(task_id, task)

    def delete_task(self, task_id: str) -> None:
        """Delete a task."""
        if self._use_redis():
            try:
                self._client.delete(f"{self.TASK_PREFIX}{task_id}")
                self._client.srem(self.TASK_LIST_KEY, task_id)
            except Exception as e:
                logger.error(f"Redis error deleting task: {e}")

        self._fallback.pop(task_id, None)

    def list_tasks(self) -> list:
        """List all task IDs."""
        if self._use_redis():
            try:
                task_ids = self._client.smembers(self.TASK_LIST_KEY)
                return list(task_ids) if task_ids else []
            except Exception as e:
                logger.error(f"Redis error listing tasks: {e}")

        return list(self._fallback.keys())

    def get_task_status(self, task_id: str) -> str:
        """Get task status quickly."""
        task = self.get_task(task_id)
        return task.get("status", "unknown") if task else "unknown"


# Global instance
task_storage = TaskStorage()