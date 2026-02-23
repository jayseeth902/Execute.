from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Mapping
from typing import Any

from client import schema


@dataclass(slots=True, init=False)
class RawMessage:
    type: str
    symbol: str
    prices: dict[str, float | int | None] = field(default_factory=dict)
    size: int | None = None
    bid: float | int | None = None
    ask: float | int | None = None
    exchange_ts: int = 0
    receive_ts: int = 0

    def __init__(self, raw: Mapping[str, Any] | None = None, **kwargs: Any) -> None:
        payload: dict[str, Any] = {}
        if raw is not None:
            payload.update(dict(raw))
        payload.update(kwargs)

        normalized = schema.normalize_aliases(payload)
        self._validate(normalized)

        self.type = str(normalized["type"])
        self.symbol = str(normalized["symbol"])
        self.prices = {
            "last": normalized["prices"].get("last"),
            "open": normalized["prices"].get("open"),
            "high": normalized["prices"].get("high"),
            "low": normalized["prices"].get("low"),
        }
        self.size = normalized.get("size")
        self.bid = normalized.get("bid")
        self.ask = normalized.get("ask")
        self.exchange_ts = int(normalized["exchange_ts"])
        self.receive_ts = int(normalized["receive_ts"])

    @staticmethod
    def _validate(normalized: Mapping[str, Any]) -> None:
        msg_type = normalized.get("type")
        if not isinstance(msg_type, str) or not msg_type.strip():
            raise ValueError("type must be a non-empty string")

        symbol = normalized.get("symbol")
        if not isinstance(symbol, str) or not symbol.strip():
            raise ValueError("symbol must be a non-empty string")

        for key in ("exchange_ts", "receive_ts"):
            value = normalized.get(key)
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"{key} must be an integer")

        size = normalized.get("size")
        if size is not None and (not isinstance(size, int) or isinstance(size, bool)):
            raise ValueError("size must be an integer when provided")

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "symbol": self.symbol,
            "prices": {
                "last": self.prices.get("last"),
                "open": self.prices.get("open"),
                "high": self.prices.get("high"),
                "low": self.prices.get("low"),
            },
            "size": self.size,
            "bid": self.bid,
            "ask": self.ask,
            "exchange_ts": self.exchange_ts,
            "receive_ts": self.receive_ts,
        }
