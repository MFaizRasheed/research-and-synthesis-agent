"""Tests for web fetch functionality."""

import pytest
from unittest.mock import patch, MagicMock
from dataclasses import asdict


class TestFetchedArticle:
    """Test FetchedArticle dataclass."""

    def test_fetched_article_creation(self):
        """Test FetchedArticle can be created."""
        from src.tools.web_fetch import FetchedArticle

        article = FetchedArticle(
            url="https://example.com/article",
            title="Test Article",
            content="Test content here",
            author="John Doe",
            published_date="2024-01-15",
            source="example.com"
        )

        assert article.url == "https://example.com/article"
        assert article.title == "Test Article"
        assert article.content == "Test content here"
        assert article.author == "John Doe"
        assert article.published_date == "2024-01-15"
        assert article.source == "example.com"

    def test_fetched_article_optional_fields(self):
        """Test FetchedArticle optional fields work correctly."""
        from src.tools.web_fetch import FetchedArticle

        article = FetchedArticle(
            url="https://example.com/article",
            title="Test",
            content="Content"
        )

        assert article.author is None
        assert article.published_date is None
        assert article.source is None


class TestFetchArticle:
    """Test fetch_article function."""

    @patch("src.tools.web_fetch.requests.get")
    def test_fetch_article_success(self, mock_get):
        """Test successful article fetch."""
        from src.tools.web_fetch import fetch_article

        mock_response = MagicMock()
        mock_response.content = b"""
        <html>
            <title>Test Article</title>
            <body>
                <article>
                    <p>Article content here.</p>
                </article>
            </body>
        </html>
        """
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        article = fetch_article("https://example.com/article")

        assert article.url == "https://example.com/article"
        assert article.title == "Test Article"
        assert "Article content" in article.content

    @patch("src.tools.web_fetch.requests.get")
    def test_fetch_article_network_error(self, mock_get):
        """Test article fetch handles network errors gracefully."""
        from src.tools.web_fetch import fetch_article

        import requests
        mock_get.side_effect = requests.Timeout("Connection timeout")

        article = fetch_article("https://example.com/article")

        assert article.url == "https://example.com/article"
        assert "Error" in article.content
        assert article.title == ""

    @patch("src.tools.web_fetch.requests.get")
    def test_fetch_article_http_error(self, mock_get):
        """Test article fetch handles HTTP errors gracefully."""
        from src.tools.web_fetch import fetch_article
        import requests

        # Create mock response with proper status_code
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.content = b""
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        article = fetch_article("https://example.com/missing")

        assert article.url == "https://example.com/missing"
        assert "Error" in article.content


class TestFetchArticles:
    """Test fetch_articles function."""

    def test_fetch_articles_respects_limit(self):
        """Test fetch_articles respects max_articles limit."""
        from src.tools.web_fetch import fetch_articles

        with patch("src.tools.web_fetch.fetch_article") as mock_fetch:
            mock_fetch.return_value = MagicMock(
                url="https://test.com",
                title="Test",
                content="Content",
                source="test.com"
            )

            urls = [f"https://test{i}.com" for i in range(10)]
            articles = fetch_articles(urls, max_articles=3)

            assert len(articles) == 3
            assert mock_fetch.call_count == 3


class TestSearchAndFetch:
    """Test search_and_fetch function."""

    @patch("src.tools.web_fetch.fetch_articles")
    @patch("src.tools.web_search.search_web")
    def test_search_and_fetch_integration(self, mock_search, mock_fetch):
        """Test search_and_fetch combines search and fetch."""
        from src.tools.web_fetch import search_and_fetch

        mock_search.return_value = [
            {"url": "https://example.com/1"},
            {"url": "https://example.com/2"},
        ]

        mock_fetch.return_value = [
            MagicMock(url="https://example.com/1", title="Article 1", content="Content 1"),
            MagicMock(url="https://example.com/2", title="Article 2", content="Content 2"),
        ]

        results = search_and_fetch("AI news", max_results=2)

        mock_search.assert_called_once_with("AI news", max_results=2)
        mock_fetch.assert_called_once()
        assert len(results) == 2