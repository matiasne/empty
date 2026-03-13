"""Transaction model."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text

from sqlalchemy.orm import relationship

from app.database import Base


class Transaction(Base):
    """Transaction model."""

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(50), unique=True, index=True, nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    transaction_type = Column(String(20), nullable=False)  # DEBIT, CREDIT
    amount = Column(Numeric(15, 2), nullable=False)
    balance_after = Column(Numeric(15, 2))
    description = Column(Text)
    reference_number = Column(String(100))
    transaction_date = Column(DateTime, default=datetime.utcnow)
    processed_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="COMPLETED")  # PENDING, COMPLETED, FAILED

    # Relationships
    account = relationship("Account", back_populates="transactions")

    def __repr__(self):
        """String representation of Transaction."""
        return f"<Transaction(id={self.id}, transaction_id='{self.transaction_id}', amount={self.amount})>"