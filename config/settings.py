from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    env: str = os.getenv("APP_ENV", "dev")
    postgres_dsn: str = os.getenv(
        "POSTGRES_DSN",
        "postgresql+asyncpg://user:pass@localhost:5432/execute",
    )
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    idle_timeout_seconds: float = float(os.getenv("IDLE_TIMEOUT_SECONDS", "5"))
    cache_ttl_seconds: int = int(os.getenv("CACHE_TTL_SECONDS", "5"))


def get_settings() -> Settings:
    return Settings()
