"""Account Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class AccountBase(BaseModel):
    """Base account schema."""

    account_number: str
    account_type: str
    balance: Decimal = Decimal("0.00")
    status: str = "ACTIVE"


class AccountCreate(AccountBase):
    """Schema for creating an account."""

    customer_id: int


class AccountUpdate(BaseModel):
    """Schema for updating an account."""

    account_type: Optional[str] = None
    balance: Optional[Decimal] = None
    status: Optional[str] = None


class Account(AccountBase):
    """Schema for account response."""

    id: int
    customer_id: int
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime] = None

    class Config:
        """Pydantic configuration."""

        from_attributes = True