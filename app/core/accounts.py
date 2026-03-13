"""Account business logic."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app import models, schemas


class AccountService:
    """Account service class."""

    def __init__(self, db: Session):
        """Initialize service with database session."""
        self.db = db

    def create_account(self, account_data: schemas.AccountCreate) -> models.Account:
        """Create a new account."""
        # Check if account with this account_number already exists
        existing = (
            self.db.query(models.Account)
            .filter(models.Account.account_number == account_data.account_number)
            .first()
        )
        if existing:
            raise ValueError(f"Account with number {account_data.account_number} already exists")

        # Check if customer exists
        customer = (
            self.db.query(models.Customer)
            .filter(models.Customer.id == account_data.customer_id)
            .first()
        )
        if not customer:
            raise ValueError(f"Customer with ID {account_data.customer_id} not found")

        # Create new account
        db_account = models.Account(**account_data.model_dump())
        self.db.add(db_account)
        self.db.commit()
        self.db.refresh(db_account)
        return db_account

    def get_account(self, account_id: int) -> Optional[models.Account]:
        """Get account by ID."""
        return (
            self.db.query(models.Account)
            .filter(models.Account.id == account_id)
            .first()
        )

    def get_account_by_number(self, account_number: str) -> Optional[models.Account]:
        """Get account by account number."""
        return (
            self.db.query(models.Account)
            .filter(models.Account.account_number == account_number)
            .first()
        )

    def get_accounts(self, skip: int = 0, limit: int = 100) -> List[models.Account]:
        """Get all accounts with pagination."""
        return self.db.query(models.Account).offset(skip).limit(limit).all()

    def get_customer_accounts(self, customer_id: int) -> List[models.Account]:
        """Get all accounts for a customer."""
        return (
            self.db.query(models.Account)
            .filter(models.Account.customer_id == customer_id)
            .all()
        )

    def update_account(
        self, account_id: int, account_data: schemas.AccountUpdate
    ) -> Optional[models.Account]:
        """Update account."""
        db_account = self.get_account(account_id)
        if not db_account:
            return None

        # Update only provided fields
        update_data = account_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_account, field, value)

        self.db.commit()
        self.db.refresh(db_account)
        return db_account

    def delete_account(self, account_id: int) -> bool:
        """Delete account."""
        db_account = self.get_account(account_id)
        if not db_account:
            return False

        self.db.delete(db_account)
        self.db.commit()
        return True
