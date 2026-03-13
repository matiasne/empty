"""Customer API endpoints."""

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import schemas
from app.core.customers import CustomerService
from app.core.integrations import ExternalIntegrationService
from app.database import get_db

logger = logging.getLogger(__name__)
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


@router.get("/search/customers")
def search_customers(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> List[schemas.Customer]:
    """Search customers by name or email."""
    service = CustomerService(db)
    return service.search_customers(q, limit=limit)


@router.get("/{customer_id}/profile")
def get_customer_profile(customer_id: int, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get customer profile with accounts."""
    service = CustomerService(db)
    profile = service.get_customer_with_accounts(customer_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Customer not found")
    return profile


@router.post("/{customer_id}/sync-external")
async def sync_customer_to_external(
    customer_id: int,
    system: str = Query("ibm", description="Target external system (ibm or third-party)"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Sync customer data to external system.

    Supported systems:
    - ibm: IBM integrated systems
    """
    service = CustomerService(db)
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    integration_service = ExternalIntegrationService()
    customer_data = {
        "id": customer.id,
        "customer_id": customer.customer_id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "phone": customer.phone,
        "address": customer.address,
        "date_of_birth": customer.date_of_birth.isoformat() if customer.date_of_birth else None,
        "created_at": customer.created_at.isoformat(),
        "updated_at": customer.updated_at.isoformat(),
    }

    result = await integration_service.sync_customer_to_external_system(customer_data, system=system)
    return result


@router.post("/{customer_id}/validate-external")
async def validate_customer_with_external(
    customer_id: int,
    system: str = Query("ibm", description="Target external system for validation"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Validate customer data with external system.

    This endpoint validates the customer data against external system rules and requirements.
    """
    service = CustomerService(db)
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    integration_service = ExternalIntegrationService()
    customer_data = {
        "id": customer.id,
        "customer_id": customer.customer_id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "phone": customer.phone,
        "address": customer.address,
        "date_of_birth": customer.date_of_birth.isoformat() if customer.date_of_birth else None,
    }

    result = await integration_service.validate_customer_with_external_system(customer_data, system=system)
    return result


@router.get("/{customer_id}/fetch-external")
async def fetch_customer_from_external(
    customer_id: int,
    system: str = Query("ibm", description="Source external system"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Fetch customer data from external system.

    This endpoint retrieves customer information from an external system and returns it
    for verification or synchronization purposes.
    """
    integration_service = ExternalIntegrationService()
    result = await integration_service.fetch_customer_from_external_system(str(customer_id), system=system)
    return result