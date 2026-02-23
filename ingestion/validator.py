from __future__ import annotations

from typing import Any, Dict, Mapping

from ingestion.normalizer import normalize_message
from service.logging import log_error


REQUIRED_COMMON = {"type", "symbol", "exchange_ts", "receive_ts"}
ALLOWED_TYPES = {"quote", "trade", "stats"}


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class ValidationError(ValueError):
    pass


def validate_raw_message(raw: Mapping[str, Any]) -> None:
    if not isinstance(raw, Mapping):
        raise TypeError("raw message must be a mapping")

    missing = REQUIRED_COMMON - set(raw.keys())
    if missing:
        raise ValueError(f"Missing required keys: {sorted(missing)}")

    msg_type = raw.get("type")
    if not isinstance(msg_type, str):
        raise ValueError("type must be a string")
    if msg_type not in ALLOWED_TYPES:
        raise ValueError(f"Unsupported type: {msg_type}")

    symbol = raw.get("symbol")
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("symbol must be a non-empty string")

    exchange_ts = raw.get("exchange_ts")
    if not isinstance(exchange_ts, int) or isinstance(exchange_ts, bool):
        raise ValueError("exchange_ts must be an integer")

    receive_ts = raw.get("receive_ts")
    if not isinstance(receive_ts, int) or isinstance(receive_ts, bool):
        raise ValueError("receive_ts must be an integer")

    prices = raw.get("prices")
    if prices is not None and not isinstance(prices, Mapping):
        raise ValueError("prices must be a mapping when provided")
    if isinstance(prices, Mapping):
        for key in ("last", "open", "high", "low"):
            value = prices.get(key)
            if value is not None and not _is_number(value):
                raise ValueError(f"prices.{key} must be a number when provided")

    size = raw.get("size")
    if size is not None and not isinstance(size, int):
        raise ValueError("size must be an integer when provided")

    bid = raw.get("bid")
    if bid is not None and not _is_number(bid):
        raise ValueError("bid must be a number when provided")

    ask = raw.get("ask")
    if ask is not None and not _is_number(ask):
        raise ValueError("ask must be a number when provided")


def validate_and_normalize(raw: Mapping[str, Any]) -> Dict[str, Any]:
    try:
        validate_raw_message(raw)
        normalized = normalize_message(raw)
        return normalized.model_dump()
    except Exception as exc:
        log_error("validation", "validation failed", error=str(exc))
        raise ValidationError(str(exc)) from exc
