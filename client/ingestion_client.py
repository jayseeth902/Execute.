from __future__ import annotations

from typing import Any

from client.http_transport import HttpTransport
from client.raw_message import RawMessage


class IngestionClient:
    def __init__(
        self,
        *,
        base_url: str = "http://127.0.0.1:8000",
        transport: HttpTransport | None = None,
        timeout_seconds: float = 5.0,
        max_retries: int = 3,
        backoff_seconds: float = 0.2,
    ) -> None:
        self._owns_transport = transport is None
        self._transport = transport or HttpTransport(
            base_url=base_url,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            backoff_seconds=backoff_seconds,
        )

    async def __aenter__(self) -> IngestionClient:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._owns_transport:
            await self._transport.aclose()

    async def send(self, raw_message: RawMessage) -> dict[str, Any]:
        return await self._transport.post_json("/ingest", raw_message.to_dict())
