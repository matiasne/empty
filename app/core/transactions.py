"""Transaction business logic."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app import models, schemas


class TransactionService:
    """Transaction service class."""

    def __init__(self, db: Session):
        """Initialize service with database session."""
        self.db = db

    def create_transaction(self, transaction_data: schemas.TransactionCreate) -> models.Transaction:
        """Create a new transaction."""
        # Check if transaction with this transaction_id already exists
        existing = (
            self.db.query(models.Transaction)
            .filter(models.Transaction.transaction_id == transaction_data.transaction_id)
            .first()
        )
        if existing:
            raise ValueError(f"Transaction with ID {transaction_data.transaction_id} already exists")

        # Check if account exists
        account = (
            self.db.query(models.Account)
            .filter(models.Account.id == transaction_data.account_id)
            .first()
        )
        if not account:
            raise ValueError(f"Account with ID {transaction_data.account_id} not found")

        # Create new transaction
        db_transaction = models.Transaction(**transaction_data.model_dump())
        self.db.add(db_transaction)
        self.db.commit()
        self.db.refresh(db_transaction)
        return db_transaction

    def get_transaction(self, transaction_id: int) -> Optional[models.Transaction]:
        """Get transaction by ID."""
        return (
            self.db.query(models.Transaction)
            .filter(models.Transaction.id == transaction_id)
            .first()
        )

    def get_transaction_by_id(self, transaction_id: str) -> Optional[models.Transaction]:
        """Get transaction by transaction_id."""
        return (
            self.db.query(models.Transaction)
            .filter(models.Transaction.transaction_id == transaction_id)
            .first()
        )

    def get_transactions(self, skip: int = 0, limit: int = 100) -> List[models.Transaction]:
        """Get all transactions with pagination."""
        return self.db.query(models.Transaction).offset(skip).limit(limit).all()

    def get_account_transactions(
        self, account_id: int, skip: int = 0, limit: int = 100
    ) -> List[models.Transaction]:
        """Get all transactions for an account."""
        return (
            self.db.query(models.Transaction)
            .filter(models.Transaction.account_id == account_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_transaction(
        self, transaction_id: int, transaction_data: schemas.TransactionUpdate
    ) -> Optional[models.Transaction]:
        """Update transaction."""
        db_transaction = self.get_transaction(transaction_id)
        if not db_transaction:
            return None

        # Update only provided fields
        update_data = transaction_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_transaction, field, value)

        self.db.commit()
        self.db.refresh(db_transaction)
        return db_transaction
