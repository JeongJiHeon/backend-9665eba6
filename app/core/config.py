"""Application configuration."""

from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = Field(default="Google Calendar Agent API", description="Application name")
    APP_VERSION: str = Field(default="1.0.0", description="Application version")
    DEBUG: bool = Field(default=False, description="Debug mode")
    ENVIRONMENT: str = Field(default="production", description="Environment")
    
    # Server
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8000, description="Server port")
    
    # Database
    DATABASE_URL: str = Field(..., description="Database connection URL")
    DATABASE_ECHO: bool = Field(default=False, description="Echo SQL queries")
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis URL")
    REDIS_CACHE_TTL: int = Field(default=3600, description="Cache TTL in seconds")
    
    # Security
    SECRET_KEY: str = Field(..., description="Secret key for JWT")
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="Access token expiry")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiry")
    
    # CORS
    ALLOWED_ORIGINS: str = Field(default="*", description="Allowed CORS origins")
    ALLOWED_METHODS: str = Field(default="*", description="Allowed HTTP methods")
    ALLOWED_HEADERS: str = Field(default="*", description="Allowed headers")
    
    # Google OAuth
    GOOGLE_CLIENT_ID: str = Field(..., description="Google OAuth client ID")
    GOOGLE_CLIENT_SECRET: str = Field(..., description="Google OAuth client secret")
    GOOGLE_REDIRECT_URI: str = Field(..., description="Google OAuth redirect URI")
    
    # OpenAI
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")
    OPENAI_MODEL: str = Field(default="gpt-4-turbo-preview", description="OpenAI model")
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = Field(default=True, description="Enable rate limiting")
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, description="Requests per minute")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    
    @validator("ALLOWED_ORIGINS", pre=True)
    def parse_origins(cls, v: str) -> List[str]:
        """Parse allowed origins from comma-separated string."""
        if v == "*":
            return ["*"]
        return [origin.strip() for origin in v.split(",")]
    
    @validator("ALLOWED_METHODS", pre=True)
    def parse_methods(cls, v: str) -> List[str]:
        """Parse allowed methods from comma-separated string."""
        if v == "*":
            return ["*"]
        return [method.strip() for method in v.split(",")]
    
    @validator("ALLOWED_HEADERS", pre=True)
    def parse_headers(cls, v: str) -> List[str]:
        """Parse allowed headers from comma-separated string."""
        if v == "*":
            return ["*"]
        return [header.strip() for header in v.split(",")]
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
