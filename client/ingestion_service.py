from __future__ import annotations

from typing import Any

from client.ingestion_client import IngestionClient
from client.message_builder import MessageBuilder


class IngestionService:
    def __init__(self, ingestion_client: IngestionClient | None = None, *, base_url: str = "http://127.0.0.1:8000") -> None:
        self._client = ingestion_client or IngestionClient(base_url=base_url)

    async def publish_trade(
        self,
        *,
        symbol: str,
        last: float | int,
        size: int | None = None,
        bid: float | int | None = None,
        ask: float | int | None = None,
        open: float | int | None = None,
        high: float | int | None = None,
        low: float | int | None = None,
        exchange_ts: int | None = None,
        receive_ts: int | None = None,
        **aliases: Any,
    ) -> dict[str, Any]:
        builder = (
            MessageBuilder()
            .with_fields(**aliases)
            .with_type("trade")
            .with_symbol(symbol)
            .with_prices(last=last, open=open, high=high, low=low)
            .with_size(size)
            .with_bid(bid)
            .with_ask(ask)
        )
        if exchange_ts is not None:
            builder.with_exchange_ts(exchange_ts)
        if receive_ts is not None:
            builder.with_receive_ts(receive_ts)

        return await self._client.send(builder.build())

    async def publish_quote(
        self,
        *,
        symbol: str,
        bid: float | int,
        ask: float | int,
        size: int | None = None,
        exchange_ts: int | None = None,
        receive_ts: int | None = None,
        **aliases: Any,
    ) -> dict[str, Any]:
        builder = (
            MessageBuilder()
            .with_fields(**aliases)
            .with_type("quote")
            .with_symbol(symbol)
            .with_bid(bid)
            .with_ask(ask)
            .with_size(size)
        )
        if exchange_ts is not None:
            builder.with_exchange_ts(exchange_ts)
        if receive_ts is not None:
            builder.with_receive_ts(receive_ts)

        return await self._client.send(builder.build())

    async def publish_generic(self, **raw_fields: Any) -> dict[str, Any]:
        builder = MessageBuilder().with_fields(**raw_fields)
        return await self._client.send(builder.build())

    async def aclose(self) -> None:
        await self._client.aclose()
