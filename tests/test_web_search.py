"""Tests for web search functionality."""

import pytest
from unittest.mock import patch, MagicMock


class TestSearchProviders:
    """Test search provider classes."""

    def test_tavily_search_instantiation(self):
        """Test TavilySearch can be instantiated."""
        from src.tools.web_search import TavilySearch

        with patch("src.tools.web_search.TavilyClient"):
            search = TavilySearch(api_key="test_key")
            assert search.api_key == "test_key"

    def test_tavily_search_uses_settings_key(self):
        """Test TavilySearch uses settings when no key provided."""
        from src.tools.web_search import TavilySearch

        with patch("src.tools.web_search.TavilyClient"):
            with patch("src.tools.web_search.settings") as mock_settings:
                mock_settings.TAVILY_API_KEY = "settings_key"
                search = TavilySearch()
                assert search.api_key == "settings_key"

    def test_duckduckgo_import(self):
        """Test DuckDuckGoSearch can be imported."""
        from src.tools.web_search import DuckDuckGoSearch
        assert DuckDuckGoSearch is not None

    def test_unknown_provider_raises_error(self):
        """Test unknown provider raises ValueError."""
        from src.tools.web_search import get_search_provider

        with pytest.raises(ValueError, match="Unknown provider"):
            get_search_provider("nonexistent")

    def test_provider_registry_contains_all(self):
        """Test all expected providers are registered."""
        from src.tools.web_search import PROVIDERS

        assert "tavily" in PROVIDERS
        assert "duckduckgo" in PROVIDERS
        assert "serper" in PROVIDERS


class TestSearchFunctions:
    """Test search functions."""

    @patch("src.tools.web_search.TavilyClient")
    def test_search_web_returns_results(self, mock_client):
        """Test search_web returns properly formatted results."""
        from src.tools.web_search import search_web

        mock_instance = MagicMock()
        mock_instance.search.return_value = {
            "results": [
                {"title": "Test Result", "url": "https://test.com", "content": "Test content"}
            ]
        }
        mock_client.return_value = mock_instance

        results = search_web("test query", max_results=5, provider="tavily")

        assert len(results) == 1
        assert results[0]["title"] == "Test Result"
        assert results[0]["url"] == "https://test.com"
        assert results[0]["source"] == "tavily"

    @patch("src.tools.web_search.TavilyClient")
    def test_search_web_respects_max_results(self, mock_client):
        """Test search_web respects max_results parameter."""
        from src.tools.web_search import search_web

        mock_instance = MagicMock()
        mock_instance.search.return_value = {
            "results": [
                {"title": f"Result {i}", "url": f"https://test{i}.com", "content": f"Content {i}"}
                for i in range(10)
            ]
        }
        mock_client.return_value = mock_instance

        results = search_web("test", max_results=3, provider="tavily")

        mock_instance.search.assert_called_once()
        call_args = mock_instance.search.call_args
        assert call_args[1]["max_results"] == 3


class TestSearchResult:
    """Test SearchResult dataclass."""

    def test_search_result_creation(self):
        """Test SearchResult can be created with all fields."""
        from src.tools.web_search import SearchResult

        result = SearchResult(
            title="Test Title",
            url="https://test.com",
            content="Test content",
            source="test"
        )

        assert result.title == "Test Title"
        assert result.url == "https://test.com"
        assert result.content == "Test content"
        assert result.source == "test"

    def test_search_result_default_values(self):
        """Test SearchResult default values."""
        from src.tools.web_search import SearchResult

        result = SearchResult(
            title="Test",
            url="https://test.com",
            content="Content",
            source="test"
        )

        # All fields are required, no defaults
        assert result.title == "Test"