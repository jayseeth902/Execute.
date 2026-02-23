from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


class PriceInfo(BaseModel):
    last: Optional[float] = None
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None


class NormalizedMessage(BaseModel):
    type: Literal["quote", "trade", "stats"]
    symbol: str = Field(min_length=1)
    prices: PriceInfo
    size: Optional[int] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    exchange_ts: int
    receive_ts: int
