"""Configuration settings with environment validation."""

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict
from loguru import logger


# Get the project root directory (parent of src)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


# Default style guides
DEFAULT_STYLE_GUIDE = """
Tone: Professional, informative, and accessible
Length: 800-1500 words
Formatting: Markdown with clear headings and bullet points
Audience: Tech-savvy professionals interested in the topic
Structure: Introduction, Main Developments, Analysis, Risks, Future Outlook, Conclusion
"""

NEWSLETTER_STYLE_GUIDE = """
Tone: Casual, engaging, and weekly newsletter style
Length: 1000-2000 words
Formatting: Markdown with emoji headers, short paragraphs
Audience: General audience subscribed to weekly newsletter
Structure: Hook, Top Stories, Deep Dive, Quick Takes, What's Next
"""

ACADEMIC_STYLE_GUIDE = """
Tone: Formal, analytical, and research-oriented
Length: 2000-4000 words
Formatting: Academic Markdown with citations
Audience: Researchers and academics
Structure: Abstract, Introduction, Methodology, Findings, Discussion, References
"""

STYLE_GUIDES = {
    "default": DEFAULT_STYLE_GUIDE,
    "newsletter": NEWSLETTER_STYLE_GUIDE,
    "academic": ACADEMIC_STYLE_GUIDE,
}


class Settings(BaseSettings):
    """Application settings with environment validation."""

    # Required environment variables
    OLLAMA_MODEL: str
    OLLAMA_BASE_URL: str
    TAVILY_API_KEY: str
    OUTPUT_FOLDER: str

    # Optional with defaults
    DEFAULT_STYLE: str = "default"
    DEFAULT_SEARCH_PROVIDER: str = "tavily"
    SERPER_API_KEY: Optional[str] = None
    REDIS_URL: Optional[str] = "redis://localhost:6379/0"
    API_KEYS: Optional[str] = None  # Comma-separated API keys for authentication
    RATE_LIMIT_PER_MINUTE: int = 60  # Rate limit for API requests
    SEARCH_CACHE_TTL: int = 3600  # Cache search results for 1 hour

    # Database configuration
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASSWORD: str = ""
    DB_NAME: str = "research_agent"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Validate on init
        self._validate()
        # Resolve OUTPUT_FOLDER to absolute path
        self._output_folder = Path(self.OUTPUT_FOLDER)
        if not self._output_folder.is_absolute():
            self._output_folder = PROJECT_ROOT / self._output_folder
        # Create the output folder if it doesn't exist
        self._output_folder.mkdir(parents=True, exist_ok=True)
        logger.info(f"Settings initialized. Output folder: {self._output_folder}")

    def _validate(self) -> None:
        """Validate required settings."""
        errors = []

        # Validate required fields are set
        if not self.OLLAMA_MODEL:
            errors.append("OLLAMA_MODEL is required")

        if not self.OLLAMA_BASE_URL:
            errors.append("OLLAMA_BASE_URL is required")

        if not self.TAVILY_API_KEY:
            errors.append("TAVILY_API_KEY is required")

        if not self.OUTPUT_FOLDER:
            errors.append("OUTPUT_FOLDER is required")

        # Validate DEFAULT_STYLE
        if self.DEFAULT_STYLE not in STYLE_GUIDES:
            errors.append(f"DEFAULT_STYLE must be one of: {list(STYLE_GUIDES.keys())}")

        # Validate DEFAULT_SEARCH_PROVIDER
        valid_providers = ["tavily", "duckduckgo", "serper"]
        if self.DEFAULT_SEARCH_PROVIDER not in valid_providers:
            errors.append(f"DEFAULT_SEARCH_PROVIDER must be one of: {valid_providers}")

        if errors:
            error_msg = "\n".join(errors)
            logger.error(f"Settings validation failed:\n{error_msg}")
            raise ValueError(f"Settings validation failed:\n{error_msg}")

        logger.info("Settings validation passed")

    @property
    def output_path(self) -> Path:
        """Return the absolute path to the output folder."""
        return self._output_folder

    def get_style_guide(self, style_name: Optional[str] = None) -> str:
        """Get style guide by name or return default."""
        if style_name is None:
            style_name = self.DEFAULT_STYLE
        return STYLE_GUIDES.get(style_name, STYLE_GUIDES["default"])

    def is_provider_available(self, provider: str) -> bool:
        """Check if a search provider is configured and available."""
        provider = provider.lower()

        if provider == "tavily":
            return bool(self.TAVILY_API_KEY)
        elif provider == "serper":
            return bool(self.SERPER_API_KEY)
        elif provider == "duckduckgo":
            return True  # No API key required
        return False


# Initialize settings (validates on import)
try:
    settings = Settings()
except ValueError as e:
    logger.error(f"Failed to initialize settings: {e}")
    raise