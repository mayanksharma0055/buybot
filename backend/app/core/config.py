"""
Centralized application configuration.

All environment-driven settings live here as a single typed Settings object,
loaded once and imported everywhere else via `get_settings()`. This avoids
scattering `os.getenv` calls throughout the codebase and gives us validation,
defaults, and IDE autocomplete for every config value.
"""

from functools import lru_cache
from typing import List
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---------- App ----------
    APP_NAME: str = "BuyBot"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    API_V1_PREFIX: str = "/api/v1"
    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_URL: str = "http://localhost:8000"

    # ---------- Security / JWT ----------
    JWT_SECRET_KEY: str = "insecure-default-change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 15

    # ---------- Database ----------
    DATABASE_URL: str = "postgresql+asyncpg://buybot:buybot_password@postgres:5432/buybot_db"
    DATABASE_URL_SYNC: str = "postgresql://buybot:buybot_password@postgres:5432/buybot_db"

    # ---------- Redis ----------
    REDIS_URL: str = "redis://redis:6379/0"
    CACHE_TTL_SECONDS: int = 300

    # ---------- Celery ----------
    CELERY_BROKER_URL: str = "redis://redis:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/2"

    # ---------- CORS ----------
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # ---------- Rate Limiting ----------
    RATE_LIMIT_PER_MINUTE: int = 60

    # ---------- AI Assistant ----------
    AI_API_KEY: str = ""
    AI_API_BASE_URL: str = "https://api.openai.com/v1"
    AI_MODEL_NAME: str = "gpt-4o-mini"
    AI_MAX_TOKENS: int = 800
    AI_TEMPERATURE: float = 0.4

    # ---------- Email ----------
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "noreply@buybot.app"
    SMTP_FROM_NAME: str = "BuyBot"

    # ---------- Scraping ----------
    SCRAPER_REQUEST_TIMEOUT: int = 15
    SCRAPER_MAX_RETRIES: int = 3
    SCRAPER_CONCURRENCY: int = 5
    SCRAPER_USER_AGENT: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
    PLAYWRIGHT_HEADLESS: bool = True
    SCRAPER_CACHE_TTL_SECONDS: int = 900

    @field_validator("CORS_ORIGINS")
    @classmethod
    def _validate_cors(cls, v: str) -> str:
        return v

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _normalize_async_database_url(cls, v: str) -> str:
        if v.startswith("postgres://"):
            v = v.replace("postgres://", "postgresql://", 1)
        if v.startswith("postgresql://"):
            v = v.replace("postgresql://", "postgresql+asyncpg://", 1)

        if v.startswith("postgresql+asyncpg://"):
            parts = urlsplit(v)
            query = dict(parse_qsl(parts.query, keep_blank_values=True))
            query.pop("sslmode", None)
            query.pop("channel_binding", None)
            query["ssl"] = "require"
            v = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))
        return v

    @field_validator("DATABASE_URL_SYNC", mode="before")
    @classmethod
    def _normalize_sync_database_url(cls, v: str) -> str:
        if v.startswith("postgres://"):
            v = v.replace("postgres://", "postgresql://", 1)
        if v.startswith("postgresql+asyncpg://"):
            v = v.replace("postgresql+asyncpg://", "postgresql://", 1)
        return v

    def model_post_init(self, __context) -> None:
        if self.DATABASE_URL.startswith("postgresql+asyncpg://"):
            sync_url = self.DATABASE_URL.replace(
                "postgresql+asyncpg://", "postgresql://", 1
            )
            parts = urlsplit(sync_url)
            query = dict(parse_qsl(parts.query, keep_blank_values=True))
            query.pop("ssl", None)
            query["sslmode"] = "require"
            self.DATABASE_URL_SYNC = urlunsplit(
                (parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment)
            )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (loaded once per process)."""
    return Settings()


settings = get_settings()
