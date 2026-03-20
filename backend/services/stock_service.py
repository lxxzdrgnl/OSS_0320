# backend/services/stock_service.py
import logging
from datetime import datetime, timedelta

import pandas as pd
import yfinance

logger = logging.getLogger("portfolio.stock")

# Memory cache: {ticker: (price, timestamp)}
_price_cache: dict[str, tuple[float, datetime]] = {}
CACHE_TTL_MINUTES = 5

# Static fallback S&P 500 list (top 30)
SP500_FALLBACK = [
    {"ticker": "AAPL", "name": "Apple Inc."},
    {"ticker": "MSFT", "name": "Microsoft Corp."},
    {"ticker": "AMZN", "name": "Amazon.com Inc."},
    {"ticker": "NVDA", "name": "NVIDIA Corp."},
    {"ticker": "GOOGL", "name": "Alphabet Inc. (A)"},
    {"ticker": "META", "name": "Meta Platforms"},
    {"ticker": "TSLA", "name": "Tesla Inc."},
    {"ticker": "BRK-B", "name": "Berkshire Hathaway B"},
    {"ticker": "JPM", "name": "JPMorgan Chase"},
    {"ticker": "V", "name": "Visa Inc."},
    {"ticker": "JNJ", "name": "Johnson & Johnson"},
    {"ticker": "UNH", "name": "UnitedHealth Group"},
    {"ticker": "XOM", "name": "Exxon Mobil"},
    {"ticker": "WMT", "name": "Walmart Inc."},
    {"ticker": "MA", "name": "Mastercard Inc."},
    {"ticker": "PG", "name": "Procter & Gamble"},
    {"ticker": "HD", "name": "Home Depot"},
    {"ticker": "CVX", "name": "Chevron Corp."},
    {"ticker": "MRK", "name": "Merck & Co."},
    {"ticker": "ABBV", "name": "AbbVie Inc."},
    {"ticker": "PEP", "name": "PepsiCo Inc."},
    {"ticker": "KO", "name": "Coca-Cola Co."},
    {"ticker": "AVGO", "name": "Broadcom Inc."},
    {"ticker": "COST", "name": "Costco Wholesale"},
    {"ticker": "AMD", "name": "Advanced Micro Devices"},
    {"ticker": "NFLX", "name": "Netflix Inc."},
    {"ticker": "INTC", "name": "Intel Corp."},
    {"ticker": "DIS", "name": "Walt Disney Co."},
    {"ticker": "CRM", "name": "Salesforce Inc."},
    {"ticker": "ADBE", "name": "Adobe Inc."},
]

_sp500_list: list[dict] = []


def load_sp500_list() -> list[dict]:
    """Load S&P 500 list from Wikipedia. Falls back to static list on failure."""
    global _sp500_list
    if _sp500_list:
        return _sp500_list
    try:
        tables = pd.read_html(
            "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",
            flavor="lxml",
        )
        df = tables[0]
        _sp500_list = [
            {"ticker": row["Symbol"].replace(".", "-"), "name": row["Security"]}
            for _, row in df.iterrows()
        ]
        logger.info(f"S&P 500 list loaded: {len(_sp500_list)} tickers")
    except Exception as e:
        logger.warning(f"Failed to load S&P 500 from Wikipedia, using fallback: {e}")
        _sp500_list = SP500_FALLBACK
    return _sp500_list


def search_stocks(query: str) -> list[dict]:
    """Search S&P 500 list by ticker or company name."""
    sp500 = load_sp500_list()
    q = query.upper()
    return [
        s for s in sp500
        if q in s["ticker"].upper() or q in s["name"].upper()
    ][:20]


def get_current_price(ticker: str) -> float:
    """Return current price with 5-minute memory cache."""
    now = datetime.utcnow()
    if ticker in _price_cache:
        price, ts = _price_cache[ticker]
        if now - ts < timedelta(minutes=CACHE_TTL_MINUTES):
            logger.info(f"Stock price cache hit: {ticker} = ${price}")
            return price

    logger.info(f"Fetching price from yfinance: {ticker}")
    t = yfinance.Ticker(ticker)
    price = t.fast_info.last_price
    if price is None:
        raise ValueError(f"Ticker not found: {ticker}")
    _price_cache[ticker] = (price, now)
    return price


def get_history(ticker: str, period: str = "1mo") -> list[dict]:
    """Return OHLCV history. period: 1wk | 1mo | 3mo | 1y"""
    valid_periods = {"1wk", "1mo", "3mo", "1y"}
    if period not in valid_periods:
        period = "1mo"
    logger.info(f"Fetching history from yfinance: {ticker} ({period})")
    df = yfinance.Ticker(ticker).history(period=period)
    if df.empty:
        raise ValueError(f"No history data for ticker: {ticker}")
    return [
        {"date": str(idx.date()), "close_usd": round(row["Close"], 4)}
        for idx, row in df.iterrows()
    ]
