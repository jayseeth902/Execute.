from __future__ import annotations

from typing import Any
import time

from client.raw_message import RawMessage


class MessageBuilder:
    def __init__(self) -> None:
        self._payload: dict[str, Any] = {}

    def with_field(self, key: str, value: Any) -> MessageBuilder:
        self._payload[key] = value
        return self

    def with_fields(self, **fields: Any) -> MessageBuilder:
        self._payload.update(fields)
        return self

    def with_type(self, msg_type: str) -> MessageBuilder:
        self._payload["type"] = msg_type
        return self

    def with_symbol(self, symbol: str) -> MessageBuilder:
        self._payload["symbol"] = symbol
        return self

    def with_prices(
        self,
        *,
        last: float | int | None = None,
        open: float | int | None = None,
        high: float | int | None = None,
        low: float | int | None = None,
    ) -> MessageBuilder:
        prices = self._payload.setdefault("prices", {})
        if not isinstance(prices, dict):
            prices = {}
            self._payload["prices"] = prices
        if last is not None:
            prices["last"] = last
        if open is not None:
            prices["open"] = open
        if high is not None:
            prices["high"] = high
        if low is not None:
            prices["low"] = low
        return self

    def with_size(self, size: int | None) -> MessageBuilder:
        self._payload["size"] = size
        return self

    def with_bid(self, bid: float | int | None) -> MessageBuilder:
        self._payload["bid"] = bid
        return self

    def with_ask(self, ask: float | int | None) -> MessageBuilder:
        self._payload["ask"] = ask
        return self

    def with_exchange_ts(self, exchange_ts: int) -> MessageBuilder:
        self._payload["exchange_ts"] = exchange_ts
        return self

    def with_receive_ts(self, receive_ts: int) -> MessageBuilder:
        self._payload["receive_ts"] = receive_ts
        return self

    def build(self) -> RawMessage:
        now_ms = int(time.time() * 1000)
        if "exchange_ts" not in self._payload:
            self._payload["exchange_ts"] = now_ms
        if "receive_ts" not in self._payload:
            self._payload["receive_ts"] = now_ms
        return RawMessage(self._payload)
