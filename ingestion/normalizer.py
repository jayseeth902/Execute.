from __future__ import annotations

from typing import Any, Mapping

from models.message import NormalizedMessage, PriceInfo


def normalize_message(raw: Mapping[str, Any]) -> NormalizedMessage:
    prices = raw.get("prices") or {}
    price_info = PriceInfo(
        last=prices.get("last"),
        open=prices.get("open"),
        high=prices.get("high"),
        low=prices.get("low"),
    )

    return NormalizedMessage(
        type=raw["type"],
        symbol=raw["symbol"],
        prices=price_info,
        size=raw.get("size"),
        bid=raw.get("bid"),
        ask=raw.get("ask"),
        exchange_ts=int(raw["exchange_ts"]),
        receive_ts=int(raw["receive_ts"]),
    )
