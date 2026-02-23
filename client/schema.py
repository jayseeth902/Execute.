from __future__ import annotations

from collections.abc import Mapping
from typing import Any
import time

REQUIRED_FIELDS: tuple[str, ...] = ("type", "symbol", "exchange_ts", "receive_ts")
OPTIONAL_FIELDS: tuple[str, ...] = ("prices", "size", "bid", "ask")

ALIASES: dict[str, tuple[str, ...]] = {
    "type": ("t", "event", "msg_type"),
    "symbol": ("sym", "s", "pair", "instrument"),
    "exchange_ts": ("ts", "timestamp", "time"),
    "receive_ts": ("recv_ts", "received_at"),
    "size": ("qty", "quantity", "amount"),
    "bid": ("best_bid",),
    "ask": ("best_ask",),
    "last": ("price", "p", "last_price", "close"),
    "open": ("open_price",),
    "high": ("high_price",),
    "low": ("low_price",),
}

_PRICE_KEYS: tuple[str, ...] = ("last", "open", "high", "low")


def _first_present(raw: Mapping[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in raw and raw[key] is not None:
            return raw[key]
    return None


def _coerce_timestamp(value: Any, fallback: int) -> int:
    if value is None:
        return fallback
    if isinstance(value, bool):
        raise ValueError("timestamp cannot be boolean")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid timestamp value: {value!r}") from exc


def normalize_aliases(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, Mapping):
        raise TypeError("raw message must be a mapping")

    now_ms = int(time.time() * 1000)

    prices_in = raw.get("prices") if isinstance(raw.get("prices"), Mapping) else {}
    prices = {
        "last": _first_present(raw, "last", *ALIASES["last"], "last") or prices_in.get("last"),
        "open": _first_present(raw, "open", *ALIASES["open"], "open") or prices_in.get("open"),
        "high": _first_present(raw, "high", *ALIASES["high"], "high") or prices_in.get("high"),
        "low": _first_present(raw, "low", *ALIASES["low"], "low") or prices_in.get("low"),
    }

    normalized = {
        "type": _first_present(raw, "type", *ALIASES["type"]),
        "symbol": _first_present(raw, "symbol", *ALIASES["symbol"]),
        "prices": {k: prices.get(k) for k in _PRICE_KEYS},
        "size": _first_present(raw, "size", *ALIASES["size"]),
        "bid": _first_present(raw, "bid", *ALIASES["bid"]),
        "ask": _first_present(raw, "ask", *ALIASES["ask"]),
        "exchange_ts": _coerce_timestamp(
            _first_present(raw, "exchange_ts", *ALIASES["exchange_ts"]),
            fallback=now_ms,
        ),
        "receive_ts": _coerce_timestamp(
            _first_present(raw, "receive_ts", *ALIASES["receive_ts"]),
            fallback=now_ms,
        ),
    }

    return normalized
