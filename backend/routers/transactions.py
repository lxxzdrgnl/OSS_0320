# backend/routers/transactions.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import TransactionCreate, TransactionItem
from ..crud import get_transactions, create_transaction, delete_transaction

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=list[TransactionItem], summary="거래 이력 조회")
def list_transactions(ticker: str | None = None, db: Session = Depends(get_db)):
    return get_transactions(db, ticker)


@router.post("", response_model=TransactionItem, status_code=201, summary="거래 기록 추가")
def add_transaction(item: TransactionCreate, db: Session = Depends(get_db)):
    return create_transaction(db, item)


@router.delete("/{tx_id}", status_code=204, summary="거래 기록 삭제")
def remove_transaction(tx_id: int, db: Session = Depends(get_db)):
    if not delete_transaction(db, tx_id):
        raise HTTPException(
            status_code=404,
            detail={"error": "NOT_FOUND", "message": f"Transaction {tx_id} not found", "status_code": 404},
        )
