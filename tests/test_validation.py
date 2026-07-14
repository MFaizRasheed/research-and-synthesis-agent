"""Tests for validation utilities."""

import pytest
from pydantic import ValidationError

from src.utils.validation import validate_workflow_input, validate_agent_state, sanitize_input
from src.models.schemas import AgentStateInput, WorkflowConfig


class TestInputValidation:
    """Test input validation."""

    def test_validate_workflow_input_valid(self):
        """Test validation with valid input."""
        result = validate_workflow_input("AI news")

        assert result["topic"] == "AI news"
        assert result["style_guide"] == "default"
        assert result["search_provider"] == "tavily"

    def test_validate_workflow_input_with_options(self):
        """Test validation with custom options."""
        result = validate_workflow_input(
            topic="Machine learning",
            style_guide="newsletter",
            search_provider="duckduckgo",
            fetch_full_content=True
        )

        assert result["topic"] == "Machine learning"
        assert result["style_guide"] == "newsletter"
        assert result["search_provider"] == "duckduckgo"
        assert result["fetch_full_content"] is True

    def test_validate_workflow_input_empty_topic(self):
        """Test validation fails with empty topic."""
        with pytest.raises(ValidationError):
            validate_workflow_input("")

    def test_validate_workflow_input_invalid_style(self):
        """Test validation fails with invalid style guide."""
        with pytest.raises(ValidationError):
            validate_workflow_input("test", style_guide="invalid_style")

    def test_validate_workflow_input_invalid_provider(self):
        """Test validation fails with invalid search provider."""
        with pytest.raises(ValidationError):
            validate_workflow_input("test", search_provider="invalid_provider")


class TestAgentStateValidation:
    """Test agent state validation."""

    def test_validate_agent_state_valid(self):
        """Test valid agent state."""
        state = {
            "topic": "AI news",
            "research_plan": "Plan"
        }

        assert validate_agent_state(state) is True

    def test_validate_agent_state_missing_topic(self):
        """Test validation fails with missing topic."""
        state = {
            "research_plan": "Plan"
        }

        assert validate_agent_state(state) is False

    def test_validate_agent_state_empty_topic(self):
        """Test validation fails with empty topic."""
        state = {
            "topic": ""
        }

        assert validate_agent_state(state) is False


class TestSanitizeInput:
    """Test input sanitization."""

    def test_sanitize_input_strips_whitespace(self):
        """Test sanitization strips whitespace."""
        result = sanitize_input("  hello  ")
        assert result == "hello"

    def test_sanitize_input_truncates_long(self):
        """Test sanitization truncates long input."""
        long_text = "a" * 20000
        result = sanitize_input(long_text, max_length=10000)
        assert len(result) == 10000

    def test_sanitize_input_empty(self):
        """Test sanitization handles empty input."""
        result = sanitize_input("")
        assert result == ""


class TestWorkflowConfig:
    """Test WorkflowConfig model."""

    def test_workflow_config_defaults(self):
        """Test WorkflowConfig default values."""
        config = WorkflowConfig(topic="test")

        assert config.topic == "test"
        assert config.style_guide == "default"
        assert config.search_provider == "tavily"
        assert config.max_search_results == 10
        assert config.max_articles_to_fetch == 5

    def test_workflow_config_max_results_limit(self):
        """Test max_search_results validation."""
        with pytest.raises(ValidationError):
            WorkflowConfig(topic="test", max_search_results=100)

    def test_workflow_config_max_articles_limit(self):
        """Test max_articles_to_fetch validation."""
        with pytest.raises(ValidationError):
            WorkflowConfig(topic="test", max_articles_to_fetch=50)