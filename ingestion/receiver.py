from __future__ import annotations

import asyncio
from typing import Any, AsyncIterator, Mapping


class RawMessageReceiver:
    def __init__(self) -> None:
        self._queue: asyncio.Queue[Mapping[str, Any]] = asyncio.Queue()

    async def push(self, raw: Mapping[str, Any]) -> None:
        await self._queue.put(raw)

    async def listen(self) -> AsyncIterator[Mapping[str, Any]]:
        while True:
            yield await self._queue.get()
