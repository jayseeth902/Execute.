from __future__ import annotations

from typing import Any, Mapping

from ingestion.normalizer import normalize_message
from ingestion.validator import validate_raw_message
from io.postgres import PostgresWriter
from io.redis import RedisWriter
from models.message import NormalizedMessage
from service.logging import log_error, log_routing


class MessageRouter:
    def __init__(self, pg_writer: PostgresWriter, redis_writer: RedisWriter) -> None:
        self._pg = pg_writer
        self._redis = redis_writer

    async def route(self, raw: Mapping[str, Any]) -> None:
        try:
            validate_raw_message(raw)
            normalized = normalize_message(raw)
            await self.route_normalized(normalized)
        except Exception as exc:
            log_error("routing", "route failed", error=str(exc))
            raise

    async def route_normalized(self, normalized: NormalizedMessage) -> None:
        payload = normalized.model_dump()
        log_routing("routing normalized message", symbol=payload.get("symbol"), type=payload.get("type"))
        await self._pg.write_message(payload)
        await self._redis.write_latest(f"latest:{payload['symbol']}", payload)
