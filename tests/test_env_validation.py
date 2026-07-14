"""Tests for environment validation."""

import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path


class TestSettingsValidation:
    """Test settings validation."""

    def test_settings_with_valid_config(self, tmp_path):
        """Test settings initializes with valid config."""
        from src.config.settings import Settings

        settings = Settings(
            OLLAMA_MODEL="gpt-oss:120b-cloud",
            OLLAMA_BASE_URL="http://localhost:11434",
            TAVILY_API_KEY="test_key",
            OUTPUT_FOLDER=str(tmp_path / "outputs")
        )

        assert settings.OLLAMA_MODEL == "gpt-oss:120b-cloud"
        assert settings.OLLAMA_BASE_URL == "http://localhost:11434"
        assert settings.TAVILY_API_KEY == "test_key"


class TestProviderAvailability:
    """Test provider availability checking."""

    def test_tavily_available_with_key(self):
        """Test Tavily is available when API key is set."""
        from src.config.settings import Settings

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="test_key",
                OUTPUT_FOLDER="outputs"
            )

            assert settings.is_provider_available("tavily") is True

    def test_tavily_unavailable_without_key(self):
        """Test Tavily is unavailable when API key is not set."""
        from src.config.settings import Settings

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="",
                OUTPUT_FOLDER="outputs"
            )

            assert settings.is_provider_available("tavily") is False

    def test_serper_available_with_key(self):
        """Test Serper is available when API key is set."""
        from src.config.settings import Settings

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="test_key",
                OUTPUT_FOLDER="outputs",
                SERPER_API_KEY="serper_key"
            )

            assert settings.is_provider_available("serper") is True

    def test_serper_unavailable_without_key(self):
        """Test Serper is unavailable when API key is not set."""
        from src.config.settings import Settings

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="test_key",
                OUTPUT_FOLDER="outputs",
                SERPER_API_KEY=""
            )

            assert settings.is_provider_available("serper") is False

    def test_duckduckgo_always_available(self):
        """Test DuckDuckGo is always available (no API key needed)."""
        from src.config.settings import Settings

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="test_key",
                OUTPUT_FOLDER="outputs"
            )

            assert settings.is_provider_available("duckduckgo") is True


class TestStyleGuides:
    """Test style guide access."""

    def test_get_style_guide_default(self):
        """Test getting default style guide."""
        from src.config.settings import STYLE_GUIDES

        style = STYLE_GUIDES.get("default", "")
        assert "Professional" in style

    def test_get_style_guide_newsletter(self):
        """Test getting newsletter style guide."""
        from src.config.settings import STYLE_GUIDES

        style = STYLE_GUIDES.get("newsletter", "")
        assert "Casual" in style

    def test_get_style_guide_academic(self):
        """Test getting academic style guide."""
        from src.config.settings import STYLE_GUIDES

        style = STYLE_GUIDES.get("academic", "")
        assert "Formal" in style

    def test_get_style_guide_unknown_returns_default(self):
        """Test getting unknown style guide returns default."""
        from src.config.settings import STYLE_GUIDES

        style = STYLE_GUIDES.get("unknown", STYLE_GUIDES["default"])
        assert style == STYLE_GUIDES["default"]


class TestOutputPath:
    """Test output path handling."""

    def test_output_path_absolute(self, tmp_path):
        """Test output path is resolved to absolute."""
        from src.config.settings import Settings

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="test_key",
                OUTPUT_FOLDER=str(tmp_path)
            )

            assert settings.output_path.is_absolute()

    def test_output_path_created_if_not_exists(self, tmp_path):
        """Test output folder is created if it doesn't exist."""
        from src.config.settings import Settings

        new_output = tmp_path / "new_outputs"

        with patch.object(Settings, '_validate', return_value=None):
            settings = Settings(
                OLLAMA_MODEL="gpt-oss:120b-cloud",
                OLLAMA_BASE_URL="http://localhost:11434",
                TAVILY_API_KEY="test_key",
                OUTPUT_FOLDER=str(new_output)
            )

            assert new_output.exists()