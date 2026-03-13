"""Application configuration settings."""

import secrets
from typing import List, Optional

from pydantic import AnyHttpUrl, PostgresDsn, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "Bank Application Migration"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = secrets.token_urlsafe(32)

    # API
    API_V1_STR: str = "/api/v1"
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | List[str]) -> List[str] | str:
        """Parse CORS origins."""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Database
    DATABASE_URL: Optional[PostgresDsn] = None
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "bank_migration"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "password"

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], values: dict) -> str:
        """Assemble database URL if not provided."""
        if isinstance(v, str):
            return v
        
        # Get values from the current instance being validated
        host = values.get("DB_HOST", "localhost")
        port = values.get("DB_PORT", 5432)
        user = values.get("DB_USER", "postgres")
        password = values.get("DB_PASSWORD", "password")
        db_name = values.get("DB_NAME", "bank_migration")
        
        return f"postgresql://{user}:{password}@{host}:{port}/{db_name}"

    # Redis (optional)
    REDIS_URL: str = "redis://localhost:6379"

    # Security
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Logging
    LOG_LEVEL: str = "INFO"

    # External Integrations
    IBM_ENDPOINT: Optional[str] = None
    IBM_API_KEY: Optional[str] = None

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        case_sensitive = True


settings = Settings()