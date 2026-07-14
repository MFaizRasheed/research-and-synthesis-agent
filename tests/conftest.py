"""Pytest configuration and fixtures."""

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Set test environment variables
os.environ["OLLAMA_MODEL"] = "gpt-oss:120b-cloud"
os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
os.environ["TAVILY_API_KEY"] = "test_tavily_key"
os.environ["OUTPUT_FOLDER"] = "outputs"
os.environ["DEFAULT_STYLE"] = "default"
os.environ["DEFAULT_SEARCH_PROVIDER"] = "tavily"


@pytest.fixture
def mock_llm():
    """Mock LLM for testing without making actual API calls."""
    mock = MagicMock()
    mock.invoke.return_value = MagicMock(content="Test response from LLM")
    return mock


@pytest.fixture
def sample_search_results():
    """Sample search results for testing."""
    return [
        {
            "title": "AI Breakthrough 2024",
            "url": "https://example.com/ai-breakthrough",
            "content": "New AI model achieves human-level performance...",
            "source": "tavily"
        },
        {
            "title": "Machine Learning Trends",
            "url": "https://example.com/ml-trends",
            "content": "Top ML trends shaping the industry...",
            "source": "tavily"
        },
    ]


@pytest.fixture
def sample_agent_state():
    """Sample agent state for testing pipeline."""
    return {
        "topic": "AI developments this week",
        "research_plan": "1. Search for AI news\n2. Analyze sources\n3. Write report",
        "memory_context": "",
        "search_results": [],
        "fetched_articles": [],
        "fetch_full_content": False,
        "research_notes": "",
        "synthesized_notes": "",
        "draft_report": "",
        "edited_report": "",
        "final_report": "",
        "style_guide": "default",
        "markdown_path": "",
        "html_path": "",
        "pdf_path": "",
        "json_path": "",
    }


@pytest.fixture
def sample_fetched_article():
    """Sample fetched article for testing."""
    from dataclasses import dataclass

    @dataclass
    class FakeArticle:
        url: str
        title: str
        content: str
        author: str = None
        published_date: str = None
        source: str = None

    return FakeArticle(
        url="https://example.com/article",
        title="Test Article",
        content="This is the full content of the test article.",
        author="John Doe",
        published_date="2024-01-15",
        source="example.com"
    )


@pytest.fixture
def temp_output_dir(tmp_path):
    """Create a temporary output directory."""
    output_dir = tmp_path / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir