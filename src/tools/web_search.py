"""Web search tools with multiple provider support."""

from typing import Protocol, Optional
from dataclasses import dataclass
from loguru import logger

from tavily import TavilyClient
from src.config.settings import settings
from src.api.middleware.circuit_breaker import CircuitState


class SearchProvider(Protocol):
    """Protocol for search providers."""

    def search(self, query: str, max_results: int) -> list[dict]:
        """Search the web and return results."""
        ...


@dataclass
class SearchResult:
    """Standardized search result."""
    title: str
    url: str
    content: str
    source: str


class TavilySearch:
    """Tavily search provider."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.TAVILY_API_KEY
        self.client = TavilyClient(api_key=self.api_key)

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        logger.info(f"Tavily search: {query} (max: {max_results})")
        try:
            response = self.client.search(query=query, max_results=max_results)
            results = response.get("results", [])
            logger.info(f"Tavily returned {len(results)} results")
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "content": r.get("content", ""),
                    "source": "tavily"
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            raise


class DuckDuckGoSearch:
    """DuckDuckGo search provider using ddg library."""

    def __init__(self):
        try:
            from duckduckgo_search import DDGS
            self.client = DDGS()
        except ImportError:
            raise ImportError("Install duckduckgo-search: pip install duckduckgo-search")

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        logger.info(f"DuckDuckGo search: {query} (max: {max_results})")
        try:
            results = self.client.text(query, max_results=max_results)
            logger.info(f"DuckDuckGo returned {len(results) if results else 0} results")
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "content": r.get("body", ""),
                    "source": "duckduckgo"
                }
                for r in (results or [])
            ]
        except Exception as e:
            logger.error(f"DuckDuckGo search failed: {e}")
            raise


class SerperSearch:
    """Serper (Google Search) provider."""

    def __init__(self, api_key: str = None):
        import os
        self.api_key = api_key or os.environ.get("SERPER_API_KEY")
        if not self.api_key:
            raise ValueError("SERPER_API_KEY not set")

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        import requests
        logger.info(f"Serper search: {query} (max: {max_results})")
        try:
            response = requests.post(
                "https://google.serper.dev/search",
                headers={
                    "X-API-KEY": self.api_key,
                    "Content-Type": "application/json"
                },
                json={"q": query, "num": max_results},
                timeout=30
            )
            response.raise_for_status()
            results = response.json().get("organic", [])
            logger.info(f"Serper returned {len(results)} results")
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("link", ""),
                    "content": r.get("snippet", ""),
                    "source": "serper"
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Serper search failed: {e}")
            raise


# Provider registry
PROVIDERS = {
    "tavily": TavilySearch,
    "duckduckgo": DuckDuckGoSearch,
    "serper": SerperSearch,
}


def get_search_provider(name: str = "tavily") -> SearchProvider:
    """Get a search provider by name."""
    provider_class = PROVIDERS.get(name.lower())
    if not provider_class:
        raise ValueError(f"Unknown provider: {name}. Available: {list(PROVIDERS.keys())}")
    return provider_class()


def search_web(
    query: str,
    max_results: int = 10,
    provider: str = "tavily",
    use_cache: bool = True
) -> list[dict]:
    """
    Search the web using the specified provider.

    Args:
        query: Search query
        max_results: Maximum number of results
        provider: Search provider name (tavily, duckduckgo, serper)
        use_cache: Whether to use caching (default: True)

    Returns:
        List of search results
    """
    from src.api.middleware.cache import search_cache
    from src.api.middleware.circuit_breaker import (
        get_circuit_breaker,
        CircuitBreakerOpenError
    )

    # Check cache first
    if use_cache:
        cached_results = search_cache.get(query, provider)
        if cached_results is not None:
            return cached_results

    # Check circuit breaker
    breaker = get_circuit_breaker(provider)
    if breaker and breaker.state == CircuitState.OPEN:
        logger.warning(f"Circuit breaker OPEN for {provider}, trying anyway")

    try:
        search_provider = get_search_provider(provider)

        # Apply circuit breaker if available
        if breaker:
            results = breaker.call(search_provider.search, query, max_results)
        else:
            results = search_provider.search(query, max_results)

        # Cache the results
        if use_cache and results:
            search_cache.set(query, provider, results)

        return results
    except CircuitBreakerOpenError as e:
        logger.error(f"Circuit breaker open for {provider}: {e}")
        # Try to return cached results even if expired
        cached = search_cache.get(query, provider)
        if cached:
            logger.info(f"Returning expired cache for {query}")
            return cached
        return []
    except Exception as e:
        logger.error(f"Web search failed for provider '{provider}': {e}")
        # Return empty list instead of raising to allow graceful degradation
        return []


# Backward compatible single-provider function
def search_web_legacy(query: str, max_results: int = 10) -> list[dict]:
    """Legacy search function using Tavily."""
    return search_web(query, max_results, "tavily")