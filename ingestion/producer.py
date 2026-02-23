"""
Purpose:
    Receive external messages and push them into the EventDrivenLoop queue.
Inputs:
    Raw message (dict).
Outputs:
    Queue submission via EventDrivenLoop.
Public API:
    produce(msg: dict)
Dependencies:
    EventDrivenLoop.
Implementation details:
    - Async produce() delegates to EventDrivenLoop.submit_message().
    - Messages are expected to be ready for normalize_message downstream.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional

from service.event_loop import EventDrivenLoop
from io.redis import RedisWriter
from service.logging import log_error, log_ingestion


class IngestionProducer:
    def __init__(
        self,
        loop: Optional[EventDrivenLoop] = None,
        redis_writer: Optional[RedisWriter] = None,
        stream_key: str = "ingestion:raw",
    ) -> None:
        self._loop = loop
        self._redis = redis_writer
        self._stream_key = stream_key

    async def produce(self, msg: Mapping[str, Any]) -> None:
        try:
            if self._redis is not None:
                await self._redis.write(self._stream_key, dict(msg))
            elif self._loop is not None:
                await self._loop.submit_message(msg)
            else:
                raise RuntimeError("no output configured for producer")
            log_ingestion("message produced", symbol=msg.get("symbol"), type=msg.get("type"))
        except Exception as exc:
            log_error("ingestion", "producer failed", error=str(exc))
            raise
