# backend/crud.py
import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from .models import Portfolio, ExchangeRateCache
from .schemas import PortfolioCreate

logger = logging.getLogger("portfolio.crud")


# --- Portfolio CRUD ---

def get_portfolio(db: Session) -> list[Portfolio]:
    return db.query(Portfolio).all()


def get_portfolio_item(db: Session, ticker: str) -> Portfolio | None:
    return db.query(Portfolio).filter(Portfolio.ticker == ticker.upper()).first()


def create_portfolio_item(db: Session, item: PortfolioCreate) -> Portfolio:
    db_item = Portfolio(
        ticker=item.ticker.upper(),
        shares=item.shares,
        avg_price_usd=item.avg_price_usd,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    logger.info(f"Added ticker: {db_item.ticker}")
    return db_item


def delete_portfolio_item(db: Session, ticker: str) -> bool:
    item = get_portfolio_item(db, ticker)
    if not item:
        return False
    db.delete(item)
    db.commit()
    logger.info(f"Deleted ticker: {ticker.upper()}")
    return True


# --- Exchange Rate Cache CRUD ---

def get_cached_rate(db: Session, currency_pair: str, ttl_hours: int = 24) -> float | None:
    cache = db.query(ExchangeRateCache).filter(
        ExchangeRateCache.currency_pair == currency_pair
    ).first()
    if not cache:
        logger.info(f"Exchange rate cache miss: {currency_pair}")
        return None
    if datetime.utcnow() - cache.fetched_at > timedelta(hours=ttl_hours):
        logger.info(f"Exchange rate cache expired: {currency_pair}")
        return None
    logger.info(f"Exchange rate cache hit: {currency_pair} = {cache.rate}")
    return cache.rate


def upsert_rate(db: Session, currency_pair: str, rate: float) -> ExchangeRateCache:
    cache = db.query(ExchangeRateCache).filter(
        ExchangeRateCache.currency_pair == currency_pair
    ).first()
    if cache:
        cache.rate = rate
        cache.fetched_at = datetime.utcnow()
    else:
        cache = ExchangeRateCache(
            currency_pair=currency_pair,
            rate=rate,
            fetched_at=datetime.utcnow(),
        )
        db.add(cache)
    db.commit()
    db.refresh(cache)
    return cache
