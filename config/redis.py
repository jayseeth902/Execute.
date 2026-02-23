from __future__ import annotations

from .settings import get_settings


def get_redis_url() -> str:
    return get_settings().redis_url
