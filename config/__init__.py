from __future__ import annotations
from pydantic import BaseModel
import os


class Settings(BaseModel):
    postgres_dsn: str = os.getenv("POSTGRES_DSN", "postgresql://user:pass@localhost:5432/db")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    cache_ttl_seconds: int = int(os.getenv("CACHE_TTL_SECONDS", "5"))
    idle_timeout_seconds: int = int(os.getenv("IDLE_TIMEOUT_SECONDS", "1"))


def get_settings() -> Settings:
    return Settings()
