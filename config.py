from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # API Configuration
    API_TITLE: str = "Trade Opportunities API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "Analyzes market data and provides trade opportunity insights for specific sectors in India"
    
    # Gemini API Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = "gemini-pro"
    
    # JWT Configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Rate Limiting Configuration
    RATE_LIMIT_REQUESTS: int = 10  # requests per window
    RATE_LIMIT_WINDOW_SECONDS: int = 60  # time window in seconds
    
    # Session Configuration
    SESSION_TIMEOUT_MINUTES: int = 30
    
    # Supported Sectors
    SUPPORTED_SECTORS: list = [
        "pharmaceuticals",
        "technology",
        "agriculture",
        "textiles",
        "automotive",
        "energy",
        "manufacturing",
        "real_estate",
        "finance",
        "logistics"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
