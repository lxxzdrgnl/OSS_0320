# backend/schemas.py
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class PortfolioCreate(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10, description="주식 티커 (예: AAPL)")
    shares: float = Field(..., gt=0, description="보유 수량")
    avg_price_usd: float = Field(..., gt=0, description="매수 평단가 (USD)")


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


class StockHistoryPoint(BaseModel):
    date: str
    close_usd: float
    close_krw: float


class ExchangeRateResponse(BaseModel):
    currency_pair: str
    rate: float
    fetched_at: datetime
    cached: bool


class ErrorResponse(BaseModel):
    error: str
    message: str
    status_code: int


class StockSearchResult(BaseModel):
    ticker: str
    name: str
