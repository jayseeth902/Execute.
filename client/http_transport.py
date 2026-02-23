from __future__ import annotations

import asyncio
from typing import Any

import httpx


class HttpTransport:
    def __init__(
        self,
        base_url: str,
        *,
        timeout_seconds: float = 5.0,
        max_retries: int = 3,
        backoff_seconds: float = 0.2,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._max_retries = max(0, max_retries)
        self._backoff_seconds = max(0.0, backoff_seconds)
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=httpx.Timeout(timeout_seconds),
            headers={"Content-Type": "application/json"},
        )

    async def __aenter__(self) -> HttpTransport:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        path = path if path.startswith("/") else f"/{path}"

        for attempt in range(self._max_retries + 1):
            try:
                response = await self._client.post(path, json=payload)
                if response.status_code >= 500 and attempt < self._max_retries:
                    await self._sleep_backoff(attempt)
                    continue
                response.raise_for_status()
                if not response.content:
                    return {}
                return response.json()
            except (httpx.TimeoutException, httpx.TransportError):
                if attempt >= self._max_retries:
                    raise
                await self._sleep_backoff(attempt)

        return {}

    async def _sleep_backoff(self, attempt: int) -> None:
        delay = self._backoff_seconds * (2 ** attempt)
        if delay > 0:
            await asyncio.sleep(delay)
