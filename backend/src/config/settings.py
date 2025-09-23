"""Application configuration and settings."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # API Keys
    openai_api_key: str = Field(..., description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key")

    # Data Provider APIs
    fred_api_key: str = Field(..., description="FRED API key for economic data")
    alpha_vantage_api_key: str = Field(..., description="Alpha Vantage API key")
    exa_api_key: Optional[str] = Field(None, description="EXA API key for search")
    tavily_api_key: Optional[str] = Field(None, description="Tavily API key for web search")

    # Optional Database
    database_url: Optional[str] = Field(None, description="Database URL for persistence")

    # Logging
    log_level: str = Field("INFO", description="Logging level")

    # Model Configuration
    econ_model: str = Field("claude-3-7-sonnet-latest", description="Model for economic analysis")
    flows_model: str = Field("claude-3-7-sonnet-latest", description="Model for flow analysis")
    synthesis_model: str = Field(
        "claude-opus-4-1-20250805", description="Model for advanced synthesis reasoning"
    )

    # API Endpoints (with defaults)
    fred_base_url: str = Field(
        "https://api.stlouisfed.org/fred", description="FRED API base URL"
    )
    alpha_vantage_base_url: str = Field(
        "https://www.alphavantage.co/query", description="Alpha Vantage API base URL"
    )

    # Timeouts
    api_timeout: int = Field(30, description="API request timeout in seconds")
    agent_timeout: int = Field(120, description="Agent execution timeout in seconds")


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings