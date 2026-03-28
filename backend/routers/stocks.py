# backend/routers/stocks.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import StockPrice, StockInfo, StockHistoryPoint, StockSearchResult
from ..services.stock_service import get_current_price, get_stock_info, get_history, search_stocks
from ..services.fx_service import get_usdkrw_rate

router = APIRouter(prefix="/stocks", tags=["Stocks"])


@router.get("/search", response_model=list[StockSearchResult], summary="S&P 500 종목 검색")
def search(q: str = Query("", description="검색어 (ticker 또는 회사명)")):
    return search_stocks(q)


@router.get("/{ticker}", response_model=StockPrice, summary="현재가 조회 (캐시 5분)")
def get_stock_price(ticker: str, db: Session = Depends(get_db)):
    try:
        price_usd = get_current_price(ticker.upper())
        rate, _ = get_usdkrw_rate(db)
        return StockPrice(
            ticker=ticker.upper(),
            price_usd=round(price_usd, 4),
            price_krw=round(price_usd * rate, 0),
            exchange_rate=rate,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail={"error": "NOT_FOUND", "message": str(e), "status_code": 404})
    except Exception as e:
        raise HTTPException(status_code=503, detail={"error": "SERVICE_ERROR", "message": str(e), "status_code": 503})


@router.get("/{ticker}/info", response_model=StockInfo, summary="종목 상세 정보 (섹터·배당·PER·52주)")
def get_info(ticker: str):
    try:
        return get_stock_info(ticker.upper())
    except Exception as e:
        raise HTTPException(status_code=503, detail={"error": "SERVICE_ERROR", "message": str(e), "status_code": 503})


@router.get("/{ticker}/history", response_model=list[StockHistoryPoint], summary="주가 히스토리 (차트용)")
def get_stock_history(
    ticker: str,
    period: str = Query("1mo", description="기간: 1d | 5d | 1mo | 3mo | 1y"),
    db: Session = Depends(get_db),
):
    try:
        history = get_history(ticker.upper(), period)
        rate, _ = get_usdkrw_rate(db)
        return [
            StockHistoryPoint(
                date=h["date"],
                open_usd=h["open_usd"],
                high_usd=h["high_usd"],
                low_usd=h["low_usd"],
                close_usd=h["close_usd"],
                close_krw=round(h["close_usd"] * rate, 0),
            )
            for h in history
        ]
    except ValueError as e:
        raise HTTPException(status_code=404, detail={"error": "NOT_FOUND", "message": str(e), "status_code": 404})
    except Exception as e:
        raise HTTPException(status_code=503, detail={"error": "SERVICE_ERROR", "message": str(e), "status_code": 503})
