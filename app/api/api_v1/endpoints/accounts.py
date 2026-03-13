"""Account API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas
from app.core.accounts import AccountService
from app.database import get_db

router = APIRouter()


@router.post("/", response_model=schemas.Account)
def create_account(account_data: schemas.AccountCreate, db: Session = Depends(get_db)):
    """Create a new account."""
    service = AccountService(db)
    try:
        return service.create_account(account_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[schemas.Account])
def list_accounts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all accounts."""
    service = AccountService(db)
    return service.get_accounts(skip=skip, limit=limit)


@router.get("/{account_id}", response_model=schemas.Account)
def get_account(account_id: int, db: Session = Depends(get_db)):
    """Get account by ID."""
    service = AccountService(db)
    account = service.get_account(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.get("/customer/{customer_id}", response_model=List[schemas.Account])
def get_customer_accounts(customer_id: int, db: Session = Depends(get_db)):
    """Get all accounts for a customer."""
    service = AccountService(db)
    return service.get_customer_accounts(customer_id)


@router.put("/{account_id}", response_model=schemas.Account)
def update_account(
    account_id: int, account_data: schemas.AccountUpdate, db: Session = Depends(get_db)
):
    """Update account."""
    service = AccountService(db)
    account = service.update_account(account_id, account_data)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.delete("/{account_id}")
def delete_account(account_id: int, db: Session = Depends(get_db)):
    """Delete account."""
    service = AccountService(db)
    success = service.delete_account(account_id)
    if not success:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"message": "Account deleted successfully"}