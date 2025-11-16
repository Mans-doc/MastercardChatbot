"""
Configuration settings for the Mastercard Chatbot application.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database (defaults to SQLite - no setup required)
    database_url: str = "sqlite:///./mastercard_chatbot.db"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    
    # Groq (Free alternative - very fast!)
    groq_api_key: Optional[str] = None
    
    # Google Gemini (Free alternative)
    google_api_key: Optional[str] = None
    
    # Hugging Face (Free alternative)
    huggingface_api_key: Optional[str] = None
    
    # LLM Provider preference: "openai", "groq", "gemini", "huggingface"
    llm_provider: str = "groq"  # Default to Groq (free & fast)
    
    # Application
    app_name: str = "Mastercard Chatbot"
    app_env: str = "development"
    debug: bool = True
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Allow reading from environment variables with different naming
        extra = "ignore"


settings = Settings()

