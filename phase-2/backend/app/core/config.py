"""
Application settings loaded from environment variables with safe local defaults
and strict production startup validation.
"""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_SQLITE_PATH = BACKEND_DIR / "phase2_todo.db"
DEV_DEFAULT_SECRET = "dev-only-insecure-secret-change-me-32bytes-min"


class Settings(BaseSettings):
    """Runtime configuration for Phase II API server."""

    app_name: str = "Evolution of Todo — Phase II API"
    environment: str = "development"
    database_url: str = f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}"
    jwt_secret_key: str = DEV_DEFAULT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    auth_rate_limit_per_minute: int = 30

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def storage_backend(self) -> str:
        return "sqlite" if self.database_url.startswith("sqlite") else "postgresql"

    def validate_production_safety(self) -> None:
        """Fail fast at startup if production secrets are insecure."""
        if self.environment.strip().lower() != "production":
            return
        if self.jwt_secret_key == DEV_DEFAULT_SECRET or len(self.jwt_secret_key) < 32:
            raise RuntimeError(
                "Unsafe JWT_SECRET_KEY in production: must be a strong secret of at least 32 characters."
            )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
