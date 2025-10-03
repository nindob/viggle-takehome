"""
Configuration management for the Free-Chat RPG game.
"""

import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """Application settings."""
    
    # Gemini API Configuration
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash-lite", env="MODEL_NAME")
    gemini_temperature: float = Field(default=0.7, env="GEMINI_TEMPERATURE")
    gemini_max_tokens: int = Field(default=1000, env="GEMINI_MAX_TOKENS")
    
    # Web Server Configuration
    web_host: str = Field(default="localhost", env="WEB_HOST")
    web_port: int = Field(default=8000, env="WEB_PORT")
    web_debug: bool = Field(default=True, env="WEB_DEBUG")
    
    # Game Configuration
    max_turns: int = Field(default=20, env="MAX_TURNS")
    context_token_limit: int = Field(default=8000, env="CONTEXT_TOKEN_LIMIT")
    session_timeout: int = Field(default=3600, env="SESSION_TIMEOUT")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/game.log", env="LOG_FILE")
    
    # Feature Flags
    enable_adaptive_resistance: bool = Field(default=True, env="ENABLE_ADAPTIVE_RESISTANCE")
    enable_branching_endings: bool = Field(default=True, env="ENABLE_BRANCHING_ENDINGS")
    enable_journal_system: bool = Field(default=True, env="ENABLE_JOURNAL_SYSTEM")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env file


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings


def validate_config() -> bool:
    """Validate configuration settings."""
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY is required")
    
    if settings.max_turns < 1:
        raise ValueError("MAX_TURNS must be at least 1")
    
    if settings.context_token_limit < 1000:
        raise ValueError("CONTEXT_TOKEN_LIMIT must be at least 1000")
    
    return True
