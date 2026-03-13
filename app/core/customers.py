"""Customer business logic."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app import models, schemas


class CustomerService:
    """Customer service class."""

    def __init__(self, db: Session):
        """Initialize service with database session."""
        self.db = db

    def create_customer(self, customer_data: schemas.CustomerCreate) -> models.Customer:
        """Create a new customer."""
        # Check if customer with this customer_id already exists
        existing = (
            self.db.query(models.Customer)
            .filter(models.Customer.customer_id == customer_data.customer_id)
            .first()
        )
        if existing:
            raise ValueError(f"Customer with ID {customer_data.customer_id} already exists")

        # Check if email already exists
        existing_email = (
            self.db.query(models.Customer)
            .filter(models.Customer.email == customer_data.email)
            .first()
        )
        if existing_email:
            raise ValueError(f"Customer with email {customer_data.email} already exists")

        # Create new customer
        db_customer = models.Customer(**customer_data.model_dump())
        self.db.add(db_customer)
        self.db.commit()
        self.db.refresh(db_customer)
        return db_customer

    def get_customer(self, customer_id: int) -> Optional[models.Customer]:
        """Get customer by ID."""
        return (
            self.db.query(models.Customer)
            .filter(models.Customer.id == customer_id)
            .first()
        )

    def get_customer_by_customer_id(self, customer_id: str) -> Optional[models.Customer]:
        """Get customer by customer_id."""
        return (
            self.db.query(models.Customer)
            .filter(models.Customer.customer_id == customer_id)
            .first()
        )

    def get_customers(self, skip: int = 0, limit: int = 100) -> List[models.Customer]:
        """Get all customers with pagination."""
        return self.db.query(models.Customer).offset(skip).limit(limit).all()

    def update_customer(
        self, customer_id: int, customer_data: schemas.CustomerUpdate
    ) -> Optional[models.Customer]:
        """Update customer."""
        db_customer = self.get_customer(customer_id)
        if not db_customer:
            return None

        # Update only provided fields
        update_data = customer_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_customer, field, value)

        self.db.commit()
        self.db.refresh(db_customer)
        return db_customer

    def delete_customer(self, customer_id: int) -> bool:
        """Delete customer."""
        db_customer = self.get_customer(customer_id)
        if not db_customer:
            return False

        self.db.delete(db_customer)
        self.db.commit()
        return True