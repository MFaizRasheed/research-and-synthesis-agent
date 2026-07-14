"""Input validation utilities."""

from typing import Any, Dict, Optional
from pydantic import ValidationError
from loguru import logger

from src.models.schemas import AgentStateInput, WorkflowConfig


def validate_workflow_input(topic: str, **kwargs) -> Dict[str, Any]:
    """
    Validate workflow input and return validated state.

    Args:
        topic: Research topic
        **kwargs: Additional workflow options

    Returns:
        Validated state dictionary

    Raises:
        ValidationError: If input validation fails
    """
    config = WorkflowConfig(topic=topic, **kwargs)
    logger.info(f"Input validated for topic: {config.topic}")

    return {
        "topic": config.topic,
        "style_guide": config.style_guide,
        "fetch_full_content": config.fetch_full_content,
        "search_provider": config.search_provider,
    }


def validate_agent_state(state: Dict[str, Any]) -> bool:
    """
    Validate agent state has required fields.

    Args:
        state: Agent state dictionary

    Returns:
        True if valid
    """
    required_fields = ["topic"]

    for field in required_fields:
        if field not in state:
            logger.warning(f"Missing required field: {field}")
            return False

        if not state[field]:
            logger.warning(f"Empty required field: {field}")
            return False

    return True


def sanitize_input(text: str, max_length: int = 10000) -> str:
    """
    Sanitize input text.

    Args:
        text: Input text
        max_length: Maximum allowed length

    Returns:
        Sanitized text
    """
    if not text:
        return ""

    # Strip whitespace
    text = text.strip()

    # Truncate if too long
    if len(text) > max_length:
        logger.warning(f"Input truncated from {len(text)} to {max_length} characters")
        text = text[:max_length]

    return text