# backend/services/fx_service.py
import logging
from datetime import date, timedelta

import httpx
from sqlalchemy.orm import Session

from ..config import get_settings
from ..crud import get_cached_rate, upsert_rate

logger = logging.getLogger("portfolio.fx")
settings = get_settings()

EXIM_API_URL = "https://www.koreaexim.go.kr/site/program/financial/exchangeJSON"


def fetch_rate_from_api() -> float:
    """Fetch USD/KRW rate from Korea Eximbank API.
    Tries today first, then falls back up to 5 previous business days."""
    with httpx.Client(timeout=10.0, verify=False, follow_redirects=True) as client:
        for days_ago in range(6):
            target = date.today() - timedelta(days=days_ago)
            params = {
                "authkey": settings.exim_api_key,
                "searchdate": target.strftime("%Y%m%d"),
                "data": "AP01",
            }
            logger.info(f"Calling Korea Eximbank API for {target}")
            try:
                resp = client.get(EXIM_API_URL, params=params)
                resp.raise_for_status()
                data = resp.json()
            except (httpx.ConnectError, httpx.TimeoutException, httpx.HTTPStatusError) as e:
                logger.warning(f"API request failed for {target}: {e}")
                break

            if not data or data[0].get("result") != 1:
                logger.info(f"No data for {target}, trying previous day...")
                continue

            for item in data:
                if item.get("cur_unit") == "USD" and item.get("deal_bas_r"):
                    rate = float(item["deal_bas_r"].replace(",", ""))
                    logger.info(f"USD/KRW = {rate} (date: {target})")
                    return rate

    # Fallback: use a hardcoded rate for demo purposes when API is unavailable
    fallback_rate = 1350.0
    logger.warning(f"All API attempts failed — using fallback rate {fallback_rate}")
    return fallback_rate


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
