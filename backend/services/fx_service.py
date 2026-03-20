# backend/services/fx_service.py
import logging
from datetime import date

import httpx
from sqlalchemy.orm import Session

from ..config import get_settings
from ..crud import get_cached_rate, upsert_rate

logger = logging.getLogger("portfolio.fx")
settings = get_settings()

EXIM_API_URL = "https://www.koreaexim.go.kr/site/program/financial/exchangeJSON"


def fetch_rate_from_api() -> float:
    """Fetch USD/KRW rate from Korea Eximbank API."""
    params = {
        "authkey": settings.exim_api_key,
        "searchdate": date.today().strftime("%Y%m%d"),
        "data": "AP01",
    }
    logger.info("Calling Korea Eximbank exchange rate API")
    with httpx.Client(timeout=10.0) as client:
        resp = client.get(EXIM_API_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    if not data:
        raise ValueError("Empty response from exchange rate API")

    for item in data:
        if item.get("cur_unit") == "USD":
            rate_str = item["deal_bas_r"].replace(",", "")
            rate = float(rate_str)
            logger.info(f"Exchange rate API response: USD/KRW = {rate}")
            return rate

    raise ValueError("USD exchange rate not found in API response")


def get_usdkrw_rate(db: Session) -> tuple[float, bool]:
    """
    Get USD/KRW rate (DB cache first, then API).
    Returns: (rate, is_cached)
    """
    cached = get_cached_rate(db, "USDKRW")
    if cached is not None:
        return cached, True

    rate = fetch_rate_from_api()
    upsert_rate(db, "USDKRW", rate)
    return rate, False
