# backend/crud.py
import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from .models import Portfolio, ExchangeRateCache, Transaction
from .schemas import PortfolioCreate, TransactionCreate

logger = logging.getLogger("portfolio.crud")


# ── Portfolio ────────────────────────────────────────────────────────────────

def get_portfolio(db: Session) -> list[Portfolio]:
    return db.query(Portfolio).all()


def get_portfolio_item(db: Session, ticker: str) -> Portfolio | None:
    return db.query(Portfolio).filter(Portfolio.ticker == ticker.upper()).first()


def create_portfolio_item(db: Session, item: PortfolioCreate) -> Portfolio:
    """Upsert: 기존 보유 종목이면 가중평균으로 합산, 없으면 신규 추가."""
    existing = get_portfolio_item(db, item.ticker)
    if existing:
        total_shares = existing.shares + item.shares
        existing.avg_price_usd = round(
            (existing.shares * existing.avg_price_usd + item.shares * item.avg_price_usd)
            / total_shares, 6,
        )
        existing.shares = round(total_shares, 8)
        db.commit()
        db.refresh(existing)
        logger.info(f"Added to existing position: {existing.ticker} total={existing.shares}")
        return existing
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


def sell_portfolio_item(db: Session, ticker: str, shares: float,
                        price_usd: float, exchange_rate: float | None,
                        note: str | None) -> tuple[Portfolio | None, Transaction]:
    """Reduce shares; remove position if fully sold. Always records SELL transaction."""
    item = get_portfolio_item(db, ticker)
    if not item:
        raise ValueError(f"{ticker} not in portfolio")
    if shares > item.shares:
        raise ValueError(f"보유 수량 초과 (보유: {item.shares}주, 매도 시도: {shares}주)")

    item.shares = round(item.shares - shares, 8)
    tx = Transaction(
        ticker=ticker.upper(),
        type="SELL",
        shares=shares,
        price_usd=price_usd,
        exchange_rate=exchange_rate,
        note=note,
    )
    db.add(tx)
    if item.shares <= 0:
        db.delete(item)
        item = None
    db.commit()
    if item:
        db.refresh(item)
    db.refresh(tx)
    logger.info(f"SELL {shares} {ticker} @ ${price_usd}")
    return item, tx


def delete_portfolio_item(db: Session, ticker: str) -> bool:
    item = get_portfolio_item(db, ticker)
    if not item:
        return False
    db.delete(item)
    db.commit()
    logger.info(f"Deleted ticker: {ticker.upper()}")
    return True


# ── Exchange Rate Cache ──────────────────────────────────────────────────────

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


# ── Transactions ─────────────────────────────────────────────────────────────

def get_transactions(db: Session, ticker: str | None = None) -> list[Transaction]:
    q = db.query(Transaction)
    if ticker:
        q = q.filter(Transaction.ticker == ticker.upper())
    return q.order_by(Transaction.created_at.desc()).all()


def create_transaction(db: Session, item: TransactionCreate) -> Transaction:
    tx = Transaction(
        ticker=item.ticker.upper(),
        type=item.type,
        shares=item.shares,
        price_usd=item.price_usd,
        exchange_rate=item.exchange_rate,
        note=item.note,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    logger.info(f"Transaction recorded: {tx.type} {tx.shares} {tx.ticker} @ ${tx.price_usd}")
    return tx


def delete_transaction(db: Session, tx_id: int) -> bool:
    tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not tx:
        return False
    db.delete(tx)
    db.commit()
    return True
