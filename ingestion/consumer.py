"""
Purpose:
    Pull messages from producer and hand them to MessageRouter.
Inputs:
    Queue of raw messages.
Outputs:
    Routed messages via MessageRouter.
Public API:
    consume()
Dependencies:
    MessageRouter.
Implementation details:
    - Async consume() waits on queue.get() and routes each raw message.
    - Downstream routing uses normalize_message -> NormalizedMessage and writes
      with PostgresWriter/RedisWriter.
"""

from __future__ import annotations

import asyncio
from typing import Any, List, Mapping, Optional

from io.redis import RedisReader
from service.logging import log_error, log_ingestion
from service.router import MessageRouter


class IngestionConsumer:
    def __init__(
        self,
        queue: Optional[asyncio.Queue[Mapping[str, Any]]],
        router: Optional[MessageRouter],
        redis_reader: Optional[RedisReader] = None,
        stream_key: str = "ingestion:raw",
        block_ms: int = 1000,
        max_batch: int = 50,
    ) -> None:
        self._queue = queue
        self._router = router
        self._redis = redis_reader
        self._stream_key = stream_key
        self._block_ms = block_ms
        self._max_batch = max_batch
        self._last_id = "0-0"

    async def consume(self) -> None:
        while True:
            if self._queue is None or self._router is None:
                await asyncio.sleep(0.1)
                continue
            raw = await self._queue.get()
            try:
                await self._router.route(raw)
            finally:
                self._queue.task_done()

    async def read_batch(self) -> List[Mapping[str, Any]]:
        if self._redis is None:
            return []
        try:
            entries = await self._redis.read_batch(
                stream=self._stream_key,
                last_id=self._last_id,
                count=self._max_batch,
                block_ms=self._block_ms,
            )
            if entries:
                self._last_id = entries[-1][0]
            payloads = [entry[1] for entry in entries]
            if payloads:
                log_ingestion("consumed batch", count=len(payloads))
            return payloads
        except Exception as exc:
            log_error("ingestion", "consumer read failed", error=str(exc))
            raise
