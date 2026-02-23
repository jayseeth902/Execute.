from __future__ import annotations

from pydantic import BaseModel, Field


class CompanyStats(BaseModel):
    symbol: str = Field(min_length=1)
    company_name: str
    sector: str
    industry: str
    market_cap: float
