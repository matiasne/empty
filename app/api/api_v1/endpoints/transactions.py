"""Transaction API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas
from app.core.transactions import TransactionService
from app.database import get_db

router = APIRouter()


@router.post("/", response_model=schemas.Transaction)
def create_transaction(
    transaction_data: schemas.TransactionCreate, db: Session = Depends(get_db)
):
    """Create a new transaction."""
    service = TransactionService(db)
    try:
        return service.create_transaction(transaction_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[schemas.Transaction])
def list_transactions(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """List all transactions."""
    service = TransactionService(db)
    return service.get_transactions(skip=skip, limit=limit)


@router.get("/{transaction_id}", response_model=schemas.Transaction)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Get transaction by ID."""
    service = TransactionService(db)
    transaction = service.get_transaction(transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


@router.get("/account/{account_id}", response_model=List[schemas.Transaction])
def get_account_transactions(
    account_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Get all transactions for an account."""
    service = TransactionService(db)
    return service.get_account_transactions(account_id, skip=skip, limit=limit)


@router.put("/{transaction_id}", response_model=schemas.Transaction)
def update_transaction(
    transaction_id: int,
    transaction_data: schemas.TransactionUpdate,
    db: Session = Depends(get_db),
):
    """Update transaction."""
    service = TransactionService(db)
    transaction = service.update_transaction(transaction_id, transaction_data)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction