# backend/routers/exchange.py
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ExchangeRateCache
from ..schemas import ExchangeRateResponse
from ..services.fx_service import get_usdkrw_rate

router = APIRouter(prefix="/exchange-rate", tags=["Exchange Rate"])


@router.get(
    "",
    response_model=ExchangeRateResponse,
    summary="USD/KRW 환율 조회 (DB 캐시 24h)",
)
def get_exchange_rate(db: Session = Depends(get_db)):
    try:
        rate, is_cached = get_usdkrw_rate(db)
        cache_row = db.query(ExchangeRateCache).filter(
            ExchangeRateCache.currency_pair == "USDKRW"
        ).first()
        return ExchangeRateResponse(
            currency_pair="USDKRW",
            rate=rate,
            fetched_at=cache_row.fetched_at if cache_row else datetime.utcnow(),
            cached=is_cached,
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))
