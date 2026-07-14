"""Caching middleware for search results."""

import json
import hashlib
import time
from typing import Optional, Any, Dict
from loguru import logger

from src.config.settings import settings


class SearchCache:
    """Cache for search results using Redis."""

    CACHE_PREFIX = "search_cache:"
    DEFAULT_TTL = 3600  # 1 hour

    def __init__(self):
        self._redis = None
        self._memory_cache: Dict[str, tuple] = {}  # (data, expiry)

    def _get_redis(self):
        """Lazy load Redis."""
        if self._redis is None:
            try:
                import redis
                redis_url = getattr(settings, 'REDIS_URL', None) or "redis://localhost:6379/0"
                self._redis = redis.from_url(redis_url, decode_responses=True)
                logger.info("Search cache Redis connected")
            except Exception as e:
                logger.warning(f"Redis not available for cache: {e}")
        return self._redis

    def _make_key(self, query: str, provider: str) -> str:
        """Create cache key from search parameters."""
        # Normalize query
        normalized = query.lower().strip()
        key_str = f"{provider}:{normalized}"
        hash_key = hashlib.md5(key_str.encode()).hexdigest()
        return f"{self.CACHE_PREFIX}{hash_key}"

    def get(self, query: str, provider: str = "tavily") -> Optional[list]:
        """Get cached search results."""
        key = self._make_key(query, provider)

        # Try Redis first
        redis_client = self._get_redis()
        if redis_client:
            try:
                cached = redis_client.get(key)
                if cached:
                    logger.info(f"Cache HIT for query: {query[:50]}...")
                    return json.loads(cached)
            except Exception as e:
                logger.warning(f"Redis cache error: {e}")

        # Fall back to memory
        if key in self._memory_cache:
            data, expiry = self._memory_cache[key]
            if time.time() < expiry:
                logger.info(f"Memory cache HIT for query: {query[:50]}...")
                return data
            else:
                del self._memory_cache[key]

        logger.info(f"Cache MISS for query: {query[:50]}...")
        return None

    def set(
        self,
        query: str,
        provider: str,
        results: list,
        ttl: int = None
    ) -> None:
        """Store search results in cache."""
        if ttl is None:
            ttl = self.DEFAULT_TTL

        key = self._make_key(query, provider)

        # Store in Redis
        redis_client = self._get_redis()
        if redis_client:
            try:
                redis_client.setex(key, ttl, json.dumps(results))
                logger.info(f"Cached results for {ttl}s: {query[:50]}...")
            except Exception as e:
                logger.warning(f"Redis cache set error: {e}")

        # Also store in memory as backup
        self._memory_cache[key] = (results, time.time() + ttl)

    def clear(self, query: str = None, provider: str = None) -> None:
        """Clear cache entries."""
        if query:
            key = self._make_key(query, provider or "tavily")
            redis_client = self._get_redis()
            if redis_client:
                redis_client.delete(key)
            self._memory_cache.pop(key, None)
            logger.info(f"Cleared cache for: {query[:50]}...")
        else:
            # Clear all
            redis_client = self._get_redis()
            if redis_client:
                for key in redis_client.keys(f"{self.CACHE_PREFIX}*"):
                    redis_client.delete(key)
            self._memory_cache.clear()
            logger.info("Cleared all search cache")

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        redis_client = self._get_redis()
        redis_count = 0
        if redis_client:
            try:
                redis_count = len(redis_client.keys(f"{self.CACHE_PREFIX}*"))
            except:
                pass

        # Clean expired memory entries
        current_time = time.time()
        valid_memory = [
            (k, v) for k, v in self._memory_cache.items()
            if current_time < v[1]
        ]
        self._memory_cache = dict(valid_memory)

        return {
            "redis_keys": redis_count,
            "memory_keys": len(self._memory_cache),
            "default_ttl": self.DEFAULT_TTL,
        }


# Global cache instance
search_cache = SearchCache()