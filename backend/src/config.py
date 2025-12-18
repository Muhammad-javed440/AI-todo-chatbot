"""
Configuration management for the AI Todo application.
Loads environment variables and provides typed configuration objects.
"""
import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = Field(..., env="DATABASE_URL")

    # Redis
    redis_url: str = Field(..., env="REDIS_URL")

    # OpenAI (for STT/TTS only)
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")

    # Anthropic Claude (for chat completions)
    anthropic_api_key: str = Field(default="", env="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(default="claude-3-5-sonnet-20241022", env="ANTHROPIC_MODEL")

    # Google Gemini (for chat completions via OpenAI-compatible endpoint)
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.0-flash", env="GEMINI_MODEL")

    # AI Provider Selection
    ai_provider: str = Field(default="gemini", env="AI_PROVIDER")

    # Session
    session_secret: str = Field(..., env="SESSION_SECRET")

    # Application
    environment: str = Field(default="development", env="ENVIRONMENT")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    api_port: int = Field(default=8000, env="API_PORT")

    # CORS
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:8000",
        env="CORS_ORIGINS"
    )

    # Authentication
    bcrypt_rounds: int = Field(default=12, env="BCRYPT_ROUNDS")
    session_max_age: int = Field(default=1800, env="SESSION_MAX_AGE")  # 30 minutes

    # Performance
    max_concurrent_users: int = Field(default=100, env="MAX_CONCURRENT_USERS")
    intent_recognition_timeout: int = Field(default=10, env="INTENT_RECOGNITION_TIMEOUT")
    voice_response_timeout: int = Field(default=2, env="VOICE_RESPONSE_TIMEOUT")

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
