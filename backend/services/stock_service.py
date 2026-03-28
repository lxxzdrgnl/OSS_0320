# backend/services/stock_service.py
import logging
from datetime import datetime, timedelta

import pandas as pd
import yfinance

logger = logging.getLogger("portfolio.stock")

# ── Price cache: {ticker: (price, timestamp)} ────────────────────────────────
_price_cache: dict[str, tuple[float, datetime]] = {}
PRICE_CACHE_TTL = 1  # minutes

# ── Info cache: {ticker: (info_dict, timestamp)} ─────────────────────────────
_info_cache: dict[str, tuple[dict, datetime]] = {}
INFO_CACHE_TTL = 60  # minutes

# ── S&P 500 list ─────────────────────────────────────────────────────────────
SP500_FALLBACK = [
    # Technology
    {"ticker": "AAPL",  "name": "Apple Inc.",                "sector": "Technology"},
    {"ticker": "MSFT",  "name": "Microsoft Corp.",           "sector": "Technology"},
    {"ticker": "NVDA",  "name": "NVIDIA Corp.",              "sector": "Technology"},
    {"ticker": "AVGO",  "name": "Broadcom Inc.",             "sector": "Technology"},
    {"ticker": "AMD",   "name": "Advanced Micro Devices",    "sector": "Technology"},
    {"ticker": "INTC",  "name": "Intel Corp.",               "sector": "Technology"},
    {"ticker": "QCOM",  "name": "Qualcomm Inc.",             "sector": "Technology"},
    {"ticker": "TXN",   "name": "Texas Instruments",         "sector": "Technology"},
    {"ticker": "AMAT",  "name": "Applied Materials",         "sector": "Technology"},
    {"ticker": "MU",    "name": "Micron Technology",         "sector": "Technology"},
    {"ticker": "LRCX",  "name": "Lam Research",              "sector": "Technology"},
    {"ticker": "KLAC",  "name": "KLA Corp.",                 "sector": "Technology"},
    {"ticker": "CRM",   "name": "Salesforce Inc.",           "sector": "Technology"},
    {"ticker": "ADBE",  "name": "Adobe Inc.",                "sector": "Technology"},
    {"ticker": "NOW",   "name": "ServiceNow",                "sector": "Technology"},
    {"ticker": "INTU",  "name": "Intuit Inc.",               "sector": "Technology"},
    {"ticker": "ORCL",  "name": "Oracle Corp.",              "sector": "Technology"},
    {"ticker": "IBM",   "name": "IBM Corp.",                 "sector": "Technology"},
    {"ticker": "HPQ",   "name": "HP Inc.",                   "sector": "Technology"},
    {"ticker": "DELL",  "name": "Dell Technologies",         "sector": "Technology"},
    # Communication Services
    {"ticker": "GOOGL", "name": "Alphabet Inc. (A)",         "sector": "Communication Services"},
    {"ticker": "GOOG",  "name": "Alphabet Inc. (C)",         "sector": "Communication Services"},
    {"ticker": "META",  "name": "Meta Platforms",            "sector": "Communication Services"},
    {"ticker": "NFLX",  "name": "Netflix Inc.",              "sector": "Communication Services"},
    {"ticker": "DIS",   "name": "Walt Disney Co.",           "sector": "Communication Services"},
    {"ticker": "CMCSA", "name": "Comcast Corp.",             "sector": "Communication Services"},
    {"ticker": "T",     "name": "AT&T Inc.",                 "sector": "Communication Services"},
    {"ticker": "VZ",    "name": "Verizon Communications",    "sector": "Communication Services"},
    {"ticker": "SPOT",  "name": "Spotify Technology",        "sector": "Communication Services"},
    # Consumer Discretionary
    {"ticker": "AMZN",  "name": "Amazon.com Inc.",           "sector": "Consumer Discretionary"},
    {"ticker": "TSLA",  "name": "Tesla Inc.",                "sector": "Consumer Discretionary"},
    {"ticker": "HD",    "name": "Home Depot",                "sector": "Consumer Discretionary"},
    {"ticker": "MCD",   "name": "McDonald's Corp.",          "sector": "Consumer Discretionary"},
    {"ticker": "SBUX",  "name": "Starbucks Corp.",           "sector": "Consumer Discretionary"},
    {"ticker": "NKE",   "name": "Nike Inc.",                 "sector": "Consumer Discretionary"},
    {"ticker": "LOW",   "name": "Lowe's Companies",          "sector": "Consumer Discretionary"},
    {"ticker": "TJX",   "name": "TJX Companies",             "sector": "Consumer Discretionary"},
    {"ticker": "BKNG",  "name": "Booking Holdings",          "sector": "Consumer Discretionary"},
    {"ticker": "ABNB",  "name": "Airbnb Inc.",               "sector": "Consumer Discretionary"},
    {"ticker": "UBER",  "name": "Uber Technologies",         "sector": "Consumer Discretionary"},
    {"ticker": "RIVN",  "name": "Rivian Automotive",         "sector": "Consumer Discretionary"},
    # Consumer Staples
    {"ticker": "WMT",   "name": "Walmart Inc.",              "sector": "Consumer Staples"},
    {"ticker": "COST",  "name": "Costco Wholesale",          "sector": "Consumer Staples"},
    {"ticker": "PG",    "name": "Procter & Gamble",          "sector": "Consumer Staples"},
    {"ticker": "KO",    "name": "Coca-Cola Co.",             "sector": "Consumer Staples"},
    {"ticker": "PEP",   "name": "PepsiCo Inc.",              "sector": "Consumer Staples"},
    {"ticker": "PM",    "name": "Philip Morris Intl.",       "sector": "Consumer Staples"},
    {"ticker": "MO",    "name": "Altria Group",              "sector": "Consumer Staples"},
    # Financials
    {"ticker": "BRK-B", "name": "Berkshire Hathaway B",      "sector": "Financials"},
    {"ticker": "JPM",   "name": "JPMorgan Chase",            "sector": "Financials"},
    {"ticker": "V",     "name": "Visa Inc.",                 "sector": "Financials"},
    {"ticker": "MA",    "name": "Mastercard Inc.",           "sector": "Financials"},
    {"ticker": "BAC",   "name": "Bank of America",           "sector": "Financials"},
    {"ticker": "WFC",   "name": "Wells Fargo",               "sector": "Financials"},
    {"ticker": "GS",    "name": "Goldman Sachs",             "sector": "Financials"},
    {"ticker": "MS",    "name": "Morgan Stanley",            "sector": "Financials"},
    {"ticker": "C",     "name": "Citigroup Inc.",            "sector": "Financials"},
    {"ticker": "AXP",   "name": "American Express",          "sector": "Financials"},
    {"ticker": "PYPL",  "name": "PayPal Holdings",           "sector": "Financials"},
    {"ticker": "COF",   "name": "Capital One Financial",     "sector": "Financials"},
    {"ticker": "BLK",   "name": "BlackRock Inc.",            "sector": "Financials"},
    {"ticker": "SCHW",  "name": "Charles Schwab",            "sector": "Financials"},
    # Health Care
    {"ticker": "JNJ",   "name": "Johnson & Johnson",         "sector": "Health Care"},
    {"ticker": "UNH",   "name": "UnitedHealth Group",        "sector": "Health Care"},
    {"ticker": "LLY",   "name": "Eli Lilly and Co.",         "sector": "Health Care"},
    {"ticker": "MRK",   "name": "Merck & Co.",               "sector": "Health Care"},
    {"ticker": "ABBV",  "name": "AbbVie Inc.",               "sector": "Health Care"},
    {"ticker": "PFE",   "name": "Pfizer Inc.",               "sector": "Health Care"},
    {"ticker": "TMO",   "name": "Thermo Fisher Scientific",  "sector": "Health Care"},
    {"ticker": "ABT",   "name": "Abbott Laboratories",       "sector": "Health Care"},
    {"ticker": "DHR",   "name": "Danaher Corp.",             "sector": "Health Care"},
    {"ticker": "BMY",   "name": "Bristol-Myers Squibb",      "sector": "Health Care"},
    {"ticker": "AMGN",  "name": "Amgen Inc.",                "sector": "Health Care"},
    {"ticker": "GILD",  "name": "Gilead Sciences",           "sector": "Health Care"},
    {"ticker": "MRNA",  "name": "Moderna Inc.",              "sector": "Health Care"},
    {"ticker": "ISRG",  "name": "Intuitive Surgical",        "sector": "Health Care"},
    # Energy
    {"ticker": "XOM",   "name": "Exxon Mobil",               "sector": "Energy"},
    {"ticker": "CVX",   "name": "Chevron Corp.",             "sector": "Energy"},
    {"ticker": "COP",   "name": "ConocoPhillips",            "sector": "Energy"},
    {"ticker": "SLB",   "name": "Schlumberger",              "sector": "Energy"},
    {"ticker": "OXY",   "name": "Occidental Petroleum",      "sector": "Energy"},
    # Industrials
    {"ticker": "CAT",   "name": "Caterpillar Inc.",          "sector": "Industrials"},
    {"ticker": "HON",   "name": "Honeywell Intl.",           "sector": "Industrials"},
    {"ticker": "UPS",   "name": "United Parcel Service",     "sector": "Industrials"},
    {"ticker": "BA",    "name": "Boeing Co.",                "sector": "Industrials"},
    {"ticker": "GE",    "name": "GE Aerospace",              "sector": "Industrials"},
    {"ticker": "RTX",   "name": "RTX Corp.",                 "sector": "Industrials"},
    {"ticker": "LMT",   "name": "Lockheed Martin",           "sector": "Industrials"},
    {"ticker": "DE",    "name": "Deere & Company",           "sector": "Industrials"},
    {"ticker": "FDX",   "name": "FedEx Corp.",               "sector": "Industrials"},
    # ETFs
    {"ticker": "SPY",   "name": "SPDR S&P 500 ETF",          "sector": "ETF"},
    {"ticker": "QQQ",   "name": "Invesco QQQ (Nasdaq 100)",  "sector": "ETF"},
    {"ticker": "VTI",   "name": "Vanguard Total Market ETF", "sector": "ETF"},
    {"ticker": "VOO",   "name": "Vanguard S&P 500 ETF",      "sector": "ETF"},
    {"ticker": "IWM",   "name": "iShares Russell 2000 ETF",  "sector": "ETF"},
    {"ticker": "SOXX",  "name": "iShares Semiconductor ETF", "sector": "ETF"},
    {"ticker": "ARKK",  "name": "ARK Innovation ETF",        "sector": "ETF"},
]

_sp500_list: list[dict] = []


def load_sp500_list() -> list[dict]:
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
            {
                "ticker": row["Symbol"].replace(".", "-"),
                "name": row["Security"],
                "sector": row.get("GICS Sector", ""),
            }
            for _, row in df.iterrows()
        ]
        logger.info(f"S&P 500 list loaded: {len(_sp500_list)} tickers")
    except Exception as e:
        logger.warning(f"Failed to load S&P 500 from Wikipedia, using fallback: {e}")
        _sp500_list = SP500_FALLBACK
    return _sp500_list


def search_stocks(query: str) -> list[dict]:
    sp500 = load_sp500_list()
    q = query.upper()
    return [
        s for s in sp500
        if q in s["ticker"].upper() or q in s["name"].upper()
    ][:20]


def get_sector_for_ticker(ticker: str) -> str | None:
    sp500 = load_sp500_list()
    for s in sp500:
        if s["ticker"] == ticker.upper():
            return s.get("sector")
    return None


def get_current_price(ticker: str) -> float:
    now = datetime.utcnow()
    if ticker in _price_cache:
        price, ts = _price_cache[ticker]
        if now - ts < timedelta(minutes=PRICE_CACHE_TTL):
            logger.info(f"Stock price cache hit: {ticker} = ${price}")
            return price

    logger.info(f"Fetching price from yfinance: {ticker}")
    t = yfinance.Ticker(ticker)
    price = t.fast_info.last_price
    if price is None:
        # fallback: latest close from 5-day history
        hist = t.history(period="5d", interval="1d")
        if not hist.empty:
            price = float(hist["Close"].iloc[-1])
    if price is None:
        raise ValueError(f"Ticker not found or no price available: {ticker}")
    _price_cache[ticker] = (price, now)
    return price


def get_stock_info(ticker: str) -> dict:
    """Fetch detailed stock info (sector, dividend, PE, 52w high/low).
    Cached for 60 minutes to avoid slow yfinance.info calls."""
    now = datetime.utcnow()
    if ticker in _info_cache:
        info, ts = _info_cache[ticker]
        if now - ts < timedelta(minutes=INFO_CACHE_TTL):
            logger.info(f"Stock info cache hit: {ticker}")
            return info

    logger.info(f"Fetching stock info from yfinance: {ticker}")
    try:
        t = yfinance.Ticker(ticker)
        raw = t.info

        div_yield = raw.get("dividendYield")
        info = {
            "ticker": ticker,
            "company_name": raw.get("longName") or raw.get("shortName"),
            "sector": raw.get("sector") or get_sector_for_ticker(ticker),
            "industry": raw.get("industry"),
            "dividend_yield": round(div_yield * 100, 2) if div_yield else None,
            "pe_ratio": raw.get("trailingPE"),
            "market_cap": raw.get("marketCap"),
            "week52_high": raw.get("fiftyTwoWeekHigh"),
            "week52_low": raw.get("fiftyTwoWeekLow"),
            "avg_volume": raw.get("averageVolume"),
        }
    except Exception as e:
        logger.warning(f"yfinance info failed for {ticker}: {e}")
        info = {
            "ticker": ticker,
            "company_name": None,
            "sector": get_sector_for_ticker(ticker),
            "industry": None,
            "dividend_yield": None,
            "pe_ratio": None,
            "market_cap": None,
            "week52_high": None,
            "week52_low": None,
            "avg_volume": None,
        }

    _info_cache[ticker] = (info, now)
    return info


_PERIOD_INTERVAL = {
    "1d":  "5m",
    "5d":  "1h",
    "1mo": "1d",
    "3mo": "1d",
    "1y":  "1d",
}


def _filter_regular_hours(df: pd.DataFrame) -> pd.DataFrame:
    """정규장 시간(09:30~16:00 ET)만 남기고 변동 없는 장외 구간 제거."""
    if df.empty:
        return df
    et_index = df.index.tz_convert("America/New_York")
    mask = (
        (et_index.time >= __import__("datetime").time(9, 30)) &
        (et_index.time <= __import__("datetime").time(16, 0))
    )
    return df[mask]


def _fetch_intraday(t: yfinance.Ticker, min_bars: int = 30) -> pd.DataFrame:
    """최근 거래일 5분봉 반환 (정규장 시간만). 오늘 데이터가 min_bars 미만이면 전날도 포함."""
    df = t.history(period="5d", interval="5m", prepost=False)
    df = _filter_regular_hours(df)
    if df.empty:
        return df

    dates = sorted(set(df.index.date))
    last_date = dates[-1]
    today_df = df[df.index.date == last_date]

    if len(today_df) >= min_bars:
        logger.info(f"Intraday: {last_date} {len(today_df)} bars")
        return today_df

    # 오늘 데이터가 적으면 전날도 포함
    if len(dates) >= 2:
        prev_date = dates[-2]
        two_day_df = df[df.index.date >= prev_date]
        logger.info(f"Intraday: {prev_date}+{last_date} {len(two_day_df)} bars (오늘 {len(today_df)}개 미만)")
        return two_day_df

    return today_df


def get_history(ticker: str, period: str = "1mo") -> list[dict]:
    if period not in _PERIOD_INTERVAL:
        period = "1mo"
    interval = _PERIOD_INTERVAL[period]
    t = yfinance.Ticker(ticker)

    if period == "1d":
        df = _fetch_intraday(t)
    else:
        logger.info(f"Fetching history from yfinance: {ticker} period={period} interval={interval}")
        df = t.history(period=period, interval=interval)

    if df.empty:
        raise ValueError(f"No history data for ticker: {ticker}")

    results = []
    for idx, row in df.iterrows():
        if interval in ("5m", "1h"):
            label = idx.strftime("%Y-%m-%d %H:%M")
        else:
            label = str(idx.date())
        results.append({
            "date":      label,
            "open_usd":  round(row["Open"],  4),
            "high_usd":  round(row["High"],  4),
            "low_usd":   round(row["Low"],   4),
            "close_usd": round(row["Close"], 4),
        })
    return results
