"""Customer API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas
from app.core.customers import CustomerService
from app.database import get_db

router = APIRouter()


@router.post("/", response_model=schemas.Customer)
def create_customer(
    customer_data: schemas.CustomerCreate, db: Session = Depends(get_db)
):
    """Create a new customer."""
    service = CustomerService(db)
    try:
        return service.create_customer(customer_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[schemas.Customer])
def list_customers(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """List all customers."""
    service = CustomerService(db)
    return service.get_customers(skip=skip, limit=limit)


@router.get("/{customer_id}", response_model=schemas.Customer)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get customer by ID."""
    service = CustomerService(db)
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.put("/{customer_id}", response_model=schemas.Customer)
def update_customer(
    customer_id: int,
    customer_data: schemas.CustomerUpdate,
    db: Session = Depends(get_db),
):
    """Update customer."""
    service = CustomerService(db)
    customer = service.update_customer(customer_id, customer_data)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Delete customer."""
    service = CustomerService(db)
    success = service.delete_customer(customer_id)
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted successfully"}