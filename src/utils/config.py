"""
Configuration management for SafePack AI
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # OpenAI Configuration
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4-turbo-preview", env="OPENAI_MODEL")
    
    # Database Configuration
    database_url: str = Field("sqlite:///./safepack_ai.db", env="DATABASE_URL")
    
    # Vector Database
    chroma_persist_directory: str = Field("./data/vector_db", env="CHROMA_PERSIST_DIRECTORY")
    
    # Application Settings
    app_name: str = Field("SafePack AI", env="APP_NAME")
    app_version: str = Field("1.0.0", env="APP_VERSION")
    debug: bool = Field(True, env="DEBUG")
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")
    
    # Scraping Configuration
    scraping_delay: float = Field(1.0, env="SCRAPING_DELAY")
    max_concurrent_requests: int = Field(5, env="MAX_CONCURRENT_REQUESTS")
    user_agent: str = Field("SafePack-AI-Bot/1.0", env="USER_AGENT")
    
    # FirstAidShop.gr Integration
    firstaidshop_api_url: str = Field("https://firstaidshop.gr/api", env="FIRSTAIDSHOP_API_URL")
    firstaidshop_api_key: Optional[str] = Field(None, env="FIRSTAIDSHOP_API_KEY")
    
    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_file: str = Field("./logs/safepack_ai.log", env="LOG_FILE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get application settings"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
