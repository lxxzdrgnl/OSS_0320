# frontend/api_client.py
import os
import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
_TIMEOUT = 15.0


def _get(path: str, params: dict = None):
    with httpx.Client(timeout=_TIMEOUT) as client:
        resp = client.get(f"{BACKEND_URL}{path}", params=params)
        resp.raise_for_status()
        return resp.json()


def _post(path: str, json: dict):
    with httpx.Client(timeout=_TIMEOUT) as client:
        resp = client.post(f"{BACKEND_URL}{path}", json=json)
        resp.raise_for_status()
        return resp.json()


def _delete(path: str) -> None:
    with httpx.Client(timeout=_TIMEOUT) as client:
        resp = client.delete(f"{BACKEND_URL}{path}")
        resp.raise_for_status()


# ── Portfolio ────────────────────────────────────────────────────────────────

def get_portfolio() -> list[dict]:
    return _get("/portfolio")

def add_portfolio_item(ticker: str, shares: float, avg_price_usd: float) -> dict:
    return _post("/portfolio", {"ticker": ticker, "shares": shares, "avg_price_usd": avg_price_usd})

def delete_portfolio_item(ticker: str) -> None:
    _delete(f"/portfolio/{ticker}")

def sell_portfolio_item(ticker: str, shares: float, price_usd: float,
                        exchange_rate: float | None = None, note: str = "") -> dict:
    return _post(f"/portfolio/{ticker}/sell", {
        "shares": shares,
        "price_usd": price_usd,
        "exchange_rate": exchange_rate,
        "note": note or None,
    })

def get_portfolio_summary() -> dict:
    return _get("/portfolio/summary")


# ── Stocks ───────────────────────────────────────────────────────────────────

def get_stock_price(ticker: str) -> dict:
    return _get(f"/stocks/{ticker}")

def get_stock_info(ticker: str) -> dict:
    return _get(f"/stocks/{ticker}/info")

def get_stock_history(ticker: str, period: str = "1mo") -> list[dict]:
    return _get(f"/stocks/{ticker}/history", params={"period": period})

def search_stocks(query: str = "") -> list[dict]:
    return _get("/stocks/search", params={"q": query})


# ── Exchange Rate ─────────────────────────────────────────────────────────────

def get_exchange_rate() -> dict:
    return _get("/exchange-rate")


# ── Transactions ─────────────────────────────────────────────────────────────

def get_transactions(ticker: str | None = None) -> list[dict]:
    params = {"ticker": ticker} if ticker else {}
    return _get("/transactions", params=params)

def add_transaction(ticker: str, tx_type: str, shares: float, price_usd: float,
                    exchange_rate: float | None = None, note: str = "") -> dict:
    return _post("/transactions", {
        "ticker": ticker,
        "type": tx_type,
        "shares": shares,
        "price_usd": price_usd,
        "exchange_rate": exchange_rate,
        "note": note or None,
    })

def delete_transaction(tx_id: int) -> None:
    _delete(f"/transactions/{tx_id}")
