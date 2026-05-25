import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App Settings
    PROJECT_NAME: str = "HERMES AI Email Assistant"
    ENV: str = "dev"
    SECRET_KEY: str = "supersecretkeychangeinproduction"
    
    # DB & Caching
    DATABASE_URL: str = "postgresql://postgres:hermes_secret_password@db:5432/hermes_db"
    REDIS_URL: str = "redis://redis:6379/0"
    
    # Google OAuth
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/callback"
    
    # Encryption Key (Must be 32 URL-safe base64-encoded bytes for Fernet)
    # We provide a default for local development, but in production, this should be generated.
    # Fernet.generate_key().decode()
    ENCRYPTION_KEY: str = "L3g3nd4ry_H3rm3s_3ncrypti0n_K3y_F0r_S3cur1ty="
    
    # LLM Settings
    LLM_PROVIDER: str = "ollama"  # "ollama" or "gemini"
    GEMINI_API_KEY: Optional[str] = None
    OLLAMA_API_URL: str = "http://host.docker.internal:11434"  # host.docker.internal allows docker to access local machine's Ollama
    
    # Development Flags
    DEV_BYPASS_OAUTH: bool = False  # Bypasses real Google OAuth for mock testing
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
