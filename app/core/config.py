from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os


class Settings(BaseSettings):
    """Application configuration using environment variables"""
    
    # ============================================
    # APPLICATION SETTINGS
    # ============================================
    APP_NAME: str = "Data Visualizer API"
    APP_DESCRIPTION: str = "Real-Time JSON -> DB Schema Visualizer + CRUD Animation Engine"
    APP_VERSION: str = "1.0.0"
    
    # ============================================
    # ENVIRONMENT
    # ============================================
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = ENVIRONMENT == "development"
    
    # ============================================
    # SERVER CONFIGURATION
    # ============================================
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # ============================================
    # SECURITY - CORS
    # ============================================
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",           # React dev server
        "http://localhost:5173",           # Vite dev server
        "http://127.0.0.1:3000",          # Local React
        "http://127.0.0.1:5173",          # Local Vite
        "http://localhost:8080",          # Alternative dev
    ]
    
    ALLOWED_HOSTS: List[str] = [
        "localhost",
        "127.0.0.1",
        "0.0.0.0",
        "*.yourdomain.com",                # Update to your domain
    ]
    
    # ============================================
    # DATABASE CONFIGURATION
    # ============================================
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:admin@localhost:5432/jsonviz"
    )
    
    DB_ECHO: bool = DEBUG  # Log SQL queries in dev mode
    DB_POOL_SIZE: int = int(os.getenv("DB_POOL_SIZE", "20"))
    DB_MAX_OVERFLOW: int = int(os.getenv("DB_MAX_OVERFLOW", "0"))
    DB_POOL_RECYCLE: int = int(os.getenv("DB_POOL_RECYCLE", "3600"))
    
    # ============================================
    # JWT / AUTHENTICATION
    # ============================================
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "your-secret-key-change-this-in-production-12345"
    )
    JWT_SECRET: str = SECRET_KEY  # Alias for backwards compatibility
    ALGORITHM: str = "HS256"
    JWT_ALGO: str = ALGORITHM  # Alias for backwards compatibility
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )
    ACCESS_EXPIRE_MIN: int = ACCESS_TOKEN_EXPIRE_MINUTES  # Alias
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(
        os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
    )
    REFRESH_EXPIRE_DAYS: int = REFRESH_TOKEN_EXPIRE_DAYS  # Alias
    
    # ============================================
    # LOGGING
    # ============================================
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # ============================================
    # RATE LIMITING
    # ============================================
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_PERIOD: int = int(os.getenv("RATE_LIMIT_PERIOD", "60"))  # seconds
    
    # ============================================
    # FILE UPLOADS
    # ============================================
    MAX_UPLOAD_SIZE: int = int(os.getenv("MAX_UPLOAD_SIZE", "52428800"))  # 50MB
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    
    # ============================================
    # CACHE (Redis)
    # ============================================
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    USE_CACHE: bool = os.getenv("USE_CACHE", "false").lower() == "true"
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))  # 1 hour
    
    # ============================================
    # BACKGROUND JOBS
    # ============================================
    USE_BACKGROUND_JOBS: bool = os.getenv("USE_BACKGROUND_JOBS", "false").lower() == "true"
    
    # ============================================
    # MONITORING & OBSERVABILITY
    # ============================================
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "false").lower() == "true"
    ENABLE_TRACING: bool = os.getenv("ENABLE_TRACING", "false").lower() == "true"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"
    )


settings = Settings()
