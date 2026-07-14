"""Pydantic models for input validation."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator


class SearchResultModel(BaseModel):
    """Search result model."""
    title: str = ""
    url: str = ""
    content: str = ""
    source: str = ""


class FetchedArticleModel(BaseModel):
    """Fetched article model."""
    url: str
    title: str = ""
    content: str = ""
    author: Optional[str] = None
    published_date: Optional[str] = None
    source: Optional[str] = None


class AgentStateInput(BaseModel):
    """Input validation for agent state."""
    topic: str = Field(..., min_length=1, max_length=500, description="Research topic")

    # Optional fields with defaults
    style_guide: str = Field(default="default", description="Style guide name")
    fetch_full_content: bool = Field(default=False, description="Whether to fetch full article content")
    search_provider: str = Field(default="tavily", description="Search provider name")

    @field_validator('topic')
    @classmethod
    def validate_topic(cls, v: str) -> str:
        """Validate topic is not empty or only whitespace."""
        if not v.strip():
            raise ValueError("Topic cannot be empty or whitespace")
        return v.strip()

    @field_validator('style_guide')
    @classmethod
    def validate_style_guide(cls, v: str) -> str:
        """Validate style guide is known."""
        valid_styles = ["default", "newsletter", "academic"]
        if v.lower() not in valid_styles:
            raise ValueError(f"Style guide must be one of: {valid_styles}")
        return v.lower()

    @field_validator('search_provider')
    @classmethod
    def validate_search_provider(cls, v: str) -> str:
        """Validate search provider is known."""
        valid_providers = ["tavily", "duckduckgo", "serper"]
        if v.lower() not in valid_providers:
            raise ValueError(f"Search provider must be one of: {valid_providers}")
        return v.lower()


class AgentStateOutput(BaseModel):
    """Output validation for agent state."""
    research_plan: str = ""
    search_results: List[Dict[str, Any]] = Field(default_factory=list)
    fetched_articles: List[Dict[str, Any]] = Field(default_factory=list)
    research_notes: str = ""
    synthesized_notes: str = ""
    draft_report: str = ""
    edited_report: str = ""
    final_report: str = ""
    markdown_path: str = ""
    html_path: str = ""
    pdf_path: str = ""
    json_path: str = ""
    memory_context: str = ""


class WorkflowConfig(BaseModel):
    """Configuration for workflow execution."""
    topic: str = Field(..., min_length=1)
    style_guide: str = Field(default="default")
    fetch_full_content: bool = Field(default=False)
    search_provider: str = Field(default="tavily")
    max_search_results: int = Field(default=10, ge=1, le=50)
    max_articles_to_fetch: int = Field(default=5, ge=1, le=20)

    @field_validator('topic')
    @classmethod
    def validate_topic(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Topic cannot be empty")
        return v.strip()

    @field_validator('style_guide')
    @classmethod
    def validate_style_guide(cls, v: str) -> str:
        valid_styles = ["default", "newsletter", "academic"]
        if v.lower() not in valid_styles:
            raise ValueError(f"Style guide must be one of: {valid_styles}")
        return v.lower()

    @field_validator('search_provider')
    @classmethod
    def validate_search_provider(cls, v: str) -> str:
        valid_providers = ["tavily", "duckduckgo", "serper"]
        if v.lower() not in valid_providers:
            raise ValueError(f"Search provider must be one of: {valid_providers}")
        return v.lower()

    @field_validator('max_search_results')
    @classmethod
    def validate_max_results(cls, v: int) -> int:
        if v < 1 or v > 50:
            raise ValueError("max_search_results must be between 1 and 50")
        return v

    @field_validator('max_articles_to_fetch')
    @classmethod
    def validate_max_articles(cls, v: int) -> int:
        if v < 1 or v > 20:
            raise ValueError("max_articles_to_fetch must be between 1 and 20")
        return v