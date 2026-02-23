"""
Purpose:
    Convert exchange-specific raw messages into internal raw dict format.
Inputs:
    raw exchange message (dict).
Outputs:
    Standardized raw dict.
Public API:
    adapt(raw: dict) -> dict
Dependencies:
    None.
Implementation details:
    - Map common exchange field aliases into internal keys.
    - Ensure timestamps exist (exchange_ts, receive_ts).
    - Ensure symbol exists, falling back to known aliases.
    - Output aligns with normalize_message -> NormalizedMessage and downstream
      PostgresWriter/RedisWriter usage in MessageRouter.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Mapping, Optional
import time

from ingestion.normalizer import normalize_message
from ingestion.validator import validate_raw_message
from io.postgres import PostgresWriter
from io.redis import RedisReader
from models.message import NormalizedMessage
from service.logging import log_error, log_ingestion
from service.router import MessageRouter


def _first_present(raw: Dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in raw and raw[key] is not None:
            return raw[key]
    return None


def adapt(raw: Dict[str, Any]) -> Dict[str, Any]:
    symbol = _first_present(raw, "symbol", "sym", "s", "pair", "instrument")
    msg_type = _first_present(raw, "type", "t", "event", "msg_type")

    prices = raw.get("prices") or {}
    if not isinstance(prices, dict):
        prices = {}

    price_payload = {
        "last": _first_present(raw, "last", "price", "p", "last_price", "close"),
        "open": _first_present(raw, "open", "open_price"),
        "high": _first_present(raw, "high", "high_price"),
        "low": _first_present(raw, "low", "low_price"),
    }
    prices = {**price_payload, **prices}

    now_ms = int(time.time() * 1000)
    exchange_ts = _first_present(raw, "exchange_ts", "ts", "timestamp", "time") or now_ms
    receive_ts = _first_present(raw, "receive_ts", "recv_ts", "received_at") or now_ms

    standardized = {
        "type": msg_type,
        "symbol": symbol,
        "prices": prices,
        "size": _first_present(raw, "size", "qty", "quantity", "amount"),
        "bid": _first_present(raw, "bid", "best_bid"),
        "ask": _first_present(raw, "ask", "best_ask"),
        "exchange_ts": int(exchange_ts),
        "receive_ts": int(receive_ts),
    }

    return standardized


class Adapter:
    def __init__(
        self,
        redis_reader: Optional[RedisReader],
        pg_writer: Optional[PostgresWriter],
        validator: Optional[Callable[[Mapping[str, Any]], None]],
        router: MessageRouter,
    ) -> None:
        self._redis_reader = redis_reader
        self._pg_writer = pg_writer
        self._validator = validator or validate_raw_message
        self._router = router

    async def process(self, raw: Mapping[str, Any]) -> NormalizedMessage:
        try:
            self._validator(raw)
            normalized = normalize_message(raw)
            log_ingestion("adapted message", symbol=normalized.symbol, type=normalized.type)
            await self._router.route_normalized(normalized)
            return normalized
        except Exception as exc:
            log_error("ingestion", "adapter failed", error=str(exc))
            raise
