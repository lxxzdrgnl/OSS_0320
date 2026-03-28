# backend/schemas.py
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class PortfolioCreate(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10)
    shares: float = Field(..., gt=0)
    avg_price_usd: float = Field(..., gt=0)


class PortfolioItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticker: str
    shares: float
    avg_price_usd: float
    created_at: datetime


class PortfolioSummary(BaseModel):
    total_value_krw: float
    total_cost_krw: float
    profit_loss_krw: float
    profit_loss_pct: float
    exchange_rate: float
    holdings_count: int


class StockPrice(BaseModel):
    ticker: str
    price_usd: float
    price_krw: float
    exchange_rate: float
    company_name: str | None = None
    change_pct: float | None = None


class StockInfo(BaseModel):
    ticker: str
    company_name: str | None = None
    sector: str | None = None
    industry: str | None = None
    dividend_yield: float | None = None   # %
    pe_ratio: float | None = None
    market_cap: float | None = None       # USD
    week52_high: float | None = None
    week52_low: float | None = None
    avg_volume: int | None = None


class StockHistoryPoint(BaseModel):
    date: str
    open_usd: float
    high_usd: float
    low_usd: float
    close_usd: float
    close_krw: float


class ExchangeRateResponse(BaseModel):
    currency_pair: str
    rate: float
    fetched_at: datetime
    cached: bool


class SellRequest(BaseModel):
    shares: float = Field(..., gt=0)
    price_usd: float = Field(..., gt=0)
    exchange_rate: float | None = None
    note: str | None = None


class TransactionCreate(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10)
    type: str = Field(..., pattern="^(BUY|SELL)$")
    shares: float = Field(..., gt=0)
    price_usd: float = Field(..., gt=0)
    exchange_rate: float | None = None
    note: str | None = None


class TransactionItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticker: str
    type: str
    shares: float
    price_usd: float
    exchange_rate: float | None
    note: str | None
    created_at: datetime


class ErrorResponse(BaseModel):
    error: str
    message: str
    status_code: int


class StockSearchResult(BaseModel):
    ticker: str
    name: str
