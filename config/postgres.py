from __future__ import annotations

from .settings import get_settings


def get_postgres_dsn() -> str:
    return get_settings().postgres_dsn
