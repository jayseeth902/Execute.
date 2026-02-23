from __future__ import annotations

import asyncio
from typing import Any, Iterable, Mapping

from service.router import MessageRouter
from service.logging import log_error, log_info
from ingestion.adapter import Adapter
from ingestion.consumer import IngestionConsumer


class EventDrivenLoop:
    def __init__(self, router: MessageRouter, idle_timeout: float) -> None:
        self._router = router
        self._idle_timeout = idle_timeout
        self.queue: asyncio.Queue[Mapping[str, Any]] = asyncio.Queue()

    async def submit_message(self, raw: Mapping[str, Any]) -> None:
        await self.queue.put(raw)

    async def run(self) -> None:
        while True:
            try:
                raw = await asyncio.wait_for(self.queue.get(), timeout=self._idle_timeout)
            except asyncio.TimeoutError:
                continue

            try:
                await self._router.route(raw)
            finally:
                self.queue.task_done()

    async def start(self, consumer: IngestionConsumer, adapter: Adapter, max_inflight: int = 25) -> None:
        log_info("event_loop", "starting event loop")
        semaphore = asyncio.Semaphore(max_inflight)
        tasks: set[asyncio.Task[None]] = set()
        try:
            while True:
                batch = await consumer.read_batch()
                if not batch:
                    await asyncio.sleep(0.05)
                    continue

                for raw in batch:
                    await semaphore.acquire()

                    async def _handle(item: Mapping[str, Any]) -> None:
                        try:
                            await adapter.process(item)
                        except Exception as exc:
                            log_error("event_loop", "adapter processing failed", error=str(exc))
                        finally:
                            semaphore.release()

                    task = asyncio.create_task(_handle(raw))
                    tasks.add(task)
                    task.add_done_callback(tasks.discard)
        except asyncio.CancelledError:
            log_info("event_loop", "cancelling event loop")
            for task in tasks:
                task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            raise
