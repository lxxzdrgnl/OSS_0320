# backend/routers/portfolio.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import PortfolioCreate, PortfolioItem, PortfolioSummary
from ..crud import (
    get_portfolio,
    get_portfolio_item,
    create_portfolio_item,
    delete_portfolio_item,
)
from ..services.stock_service import get_current_price
from ..services.fx_service import get_usdkrw_rate

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])


@router.get("", response_model=list[PortfolioItem], summary="포트폴리오 종목 목록")
def list_portfolio(db: Session = Depends(get_db)):
    return get_portfolio(db)


@router.get("/summary", response_model=PortfolioSummary, summary="포트폴리오 총 평가 요약")
def get_summary(db: Session = Depends(get_db)):
    items = get_portfolio(db)
    rate, _ = get_usdkrw_rate(db)

    if not items:
        return PortfolioSummary(
            total_value_krw=0,
            total_cost_krw=0,
            profit_loss_krw=0,
            profit_loss_pct=0,
            exchange_rate=rate,
            holdings_count=0,
        )

    total_value_usd = 0.0
    total_cost_usd = 0.0

    for item in items:
        try:
            current_price = get_current_price(item.ticker)
        except Exception:
            current_price = item.avg_price_usd
        total_value_usd += current_price * item.shares
        total_cost_usd += item.avg_price_usd * item.shares

    total_value_krw = total_value_usd * rate
    total_cost_krw = total_cost_usd * rate
    profit_loss_krw = total_value_krw - total_cost_krw
    profit_loss_pct = (profit_loss_krw / total_cost_krw * 100) if total_cost_krw else 0

    return PortfolioSummary(
        total_value_krw=round(total_value_krw, 0),
        total_cost_krw=round(total_cost_krw, 0),
        profit_loss_krw=round(profit_loss_krw, 0),
        profit_loss_pct=round(profit_loss_pct, 2),
        exchange_rate=rate,
        holdings_count=len(items),
    )


@router.post("", response_model=PortfolioItem, status_code=201, summary="종목 추가")
def add_portfolio_item(item: PortfolioCreate, db: Session = Depends(get_db)):
    existing = get_portfolio_item(db, item.ticker)
    if existing:
        raise HTTPException(
            status_code=409,
            detail={
                "error": "CONFLICT",
                "message": f"{item.ticker.upper()} is already in your portfolio.",
                "status_code": 409,
            },
        )
    return create_portfolio_item(db, item)


@router.delete("/{ticker}", status_code=204, summary="종목 삭제")
def remove_portfolio_item(ticker: str, db: Session = Depends(get_db)):
    deleted = delete_portfolio_item(db, ticker)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "NOT_FOUND",
                "message": f"{ticker.upper()} not found in portfolio.",
                "status_code": 404,
            },
        )
