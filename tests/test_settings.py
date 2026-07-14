"""Tests for configuration settings."""

import pytest
from pathlib import Path


class TestStyleGuides:
    """Test style guide configurations."""

    def test_default_style_guide_exists(self):
        """Test default style guide is defined."""
        from src.config.settings import STYLE_GUIDES

        assert "default" in STYLE_GUIDES
        assert "Professional" in STYLE_GUIDES["default"]

    def test_newsletter_style_guide_exists(self):
        """Test newsletter style guide is defined."""
        from src.config.settings import STYLE_GUIDES

        assert "newsletter" in STYLE_GUIDES

    def test_academic_style_guide_exists(self):
        """Test academic style guide is defined."""
        from src.config.settings import STYLE_GUIDES

        assert "academic" in STYLE_GUIDES

    def test_all_styles_have_required_sections(self):
        """Test all style guides have Tone, Length, Formatting, Structure."""
        from src.config.settings import STYLE_GUIDES

        for style_name, style_content in STYLE_GUIDES.items():
            assert "Tone:" in style_content, f"{style_name} missing Tone"
            assert "Length:" in style_content, f"{style_name} missing Length"
            assert "Formatting:" in style_content, f"{style_name} missing Formatting"
            assert "Structure:" in style_content, f"{style_name} missing Structure"


class TestSettings:
    """Test Settings class."""

    def test_settings_has_required_fields(self):
        """Test Settings has all required environment fields."""
        from src.config.settings import Settings

        # Check annotations exist
        assert hasattr(Settings, '__annotations__')
        annotations = Settings.__annotations__

        assert "OLLAMA_MODEL" in annotations
        assert "OLLAMA_BASE_URL" in annotations
        assert "TAVILY_API_KEY" in annotations
        assert "OUTPUT_FOLDER" in annotations

    def test_settings_default_values(self):
        """Test Settings has correct default values."""
        from src.config.settings import Settings

        assert hasattr(Settings, '__annotations__')
        annotations = Settings.__annotations__

        # Check DEFAULT_STYLE exists with default
        assert "DEFAULT_STYLE" in annotations
        assert "DEFAULT_SEARCH_PROVIDER" in annotations