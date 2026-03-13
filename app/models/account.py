"""Account model."""

from datetime import datetime
from decimal import Decimal
from typing import List

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.database import Base


class Account(Base):
    """Account model."""

    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    account_number = Column(String(20), unique=True, index=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    account_type = Column(String(50), nullable=False)  # CHECKING, SAVINGS, etc.
    balance = Column(Numeric(15, 2), default=Decimal("0.00"))
    status = Column(String(20), default="ACTIVE")  # ACTIVE, CLOSED, FROZEN
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime)

    # Relationships
    customer = relationship("Customer", back_populates="accounts")
    transactions: List["Transaction"] = relationship("Transaction", back_populates="account")

    def __repr__(self):
        """String representation of Account."""
        return f"<Account(id={self.id}, account_number='{self.account_number}', balance={self.balance})>"