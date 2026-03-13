"""Transaction Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class TransactionBase(BaseModel):
    """Base transaction schema."""

    transaction_id: str
    transaction_type: str
    amount: Decimal
    description: Optional[str] = None
    reference_number: Optional[str] = None


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction."""

    account_id: int


class TransactionUpdate(BaseModel):
    """Schema for updating a transaction."""

    description: Optional[str] = None
    status: Optional[str] = None


class Transaction(TransactionBase):
    """Schema for transaction response."""

    id: int
    account_id: int
    balance_after: Optional[Decimal] = None
    transaction_date: datetime
    processed_date: datetime
    status: str = "COMPLETED"

    class Config:
        """Pydantic configuration."""

        from_attributes = True