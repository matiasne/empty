"""Customer Services API endpoints for external integrations and advanced operations."""

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.customers import CustomerService
from app.core.integrations import ExternalIntegrationService
from app.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter()


# =====================================================================
# Customer Data Management Endpoints
# =====================================================================


@router.post("/", response_model=schemas.Customer, status_code=status.HTTP_201_CREATED)
async def create_customer_service(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
) -> schemas.Customer:
    """
    Create a new customer with CRUD operations.

    **Request Body:**
    - customer_id: Unique customer identifier
    - first_name: Customer's first name
    - last_name: Customer's last name
    - email: Customer's email address
    - phone: Customer's phone number (optional)
    - address: Customer's address (optional)
    - date_of_birth: Customer's date of birth (optional)

    **Returns:** Created customer object with ID and timestamps
    """
    service = CustomerService(db)
    try:
        return service.create_customer(customer_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[schemas.Customer])
def list_customers_service(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> List[schemas.Customer]:
    """
    List all customers with pagination.

    **Query Parameters:**
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records to return (default: 100, max: 500)

    **Returns:** List of customer objects
    """
    service = CustomerService(db)
    return service.get_customers(skip=skip, limit=limit)


@router.get("/{customer_id}", response_model=schemas.Customer)
def get_customer_service(
    customer_id: int,
    db: Session = Depends(get_db),
) -> schemas.Customer:
    """
    Get a specific customer by ID.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Returns:** Customer object or 404 if not found
    """
    service = CustomerService(db)
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )
    return customer


@router.put("/{customer_id}", response_model=schemas.Customer)
def update_customer_service(
    customer_id: int,
    customer_data: schemas.CustomerUpdate,
    db: Session = Depends(get_db),
) -> schemas.Customer:
    """
    Update an existing customer.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Request Body:**
    All fields are optional. Only provided fields will be updated.

    **Returns:** Updated customer object or 404 if not found
    """
    service = CustomerService(db)
    customer = service.update_customer(customer_id, customer_data)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )
    return customer


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer_service(
    customer_id: int,
    db: Session = Depends(get_db),
) -> None:
    """
    Delete a customer.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Returns:** 204 No Content on success, 404 if not found
    """
    service = CustomerService(db)
    success = service.delete_customer(customer_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )


# =====================================================================
# Advanced Search and Query Endpoints
# =====================================================================


@router.get("/search/by-term")
def search_customers_service(
    q: str = Query(..., min_length=1, max_length=100, description="Search term for name or email"),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> List[schemas.Customer]:
    """
    Search customers by name or email.

    **Query Parameters:**
    - q: Search term (required)
    - limit: Maximum number of results (default: 100, max: 500)

    **Returns:** List of matching customers
    """
    service = CustomerService(db)
    return service.search_customers(q, limit=limit)


@router.get("/{customer_id}/profile-with-accounts")
def get_customer_profile_with_accounts(
    customer_id: int,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Get customer profile with all associated accounts.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Returns:** Customer profile including list of accounts with balances
    """
    service = CustomerService(db)
    profile = service.get_customer_with_accounts(customer_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )
    return profile


# =====================================================================
# External System Integration Endpoints
# =====================================================================


@router.post("/{customer_id}/sync-to-external-system", status_code=status.HTTP_202_ACCEPTED)
async def sync_customer_to_external_system(
    customer_id: int,
    system: str = Query(
        "ibm",
        description="Target external system (ibm, sap, oracle, etc.)",
        regex="^[a-z0-9-]+$",
    ),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Sync customer data to external system.

    This endpoint facilitates data synchronization with external systems
    like IBM and other third-party tools.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Query Parameters:**
    - system: Target system identifier (default: ibm)

    **Supported Systems:**
    - ibm: IBM integrated systems
    - Other systems can be configured

    **Returns:** Sync status and result details
    """
    service = CustomerService(db)
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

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
    
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=result.get("message", "Failed to sync with external system"),
        )
    
    return result


@router.post("/{customer_id}/validate-with-external-system")
async def validate_customer_with_external_system(
    customer_id: int,
    system: str = Query("ibm", description="Target external system for validation"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Validate customer data with external system.

    This endpoint validates the customer data against external system rules
    and compliance requirements.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Query Parameters:**
    - system: Target system for validation (default: ibm)

    **Returns:** Validation result with is_valid flag
    """
    service = CustomerService(db)
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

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


@router.get("/{customer_id}/fetch-from-external-system")
async def fetch_customer_from_external_system(
    customer_id: int,
    system: str = Query("ibm", description="Source external system"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Fetch customer data from external system.

    This endpoint retrieves customer information from an external system
    for verification or synchronization purposes.

    **Path Parameters:**
    - customer_id: The unique database ID of the customer

    **Query Parameters:**
    - system: Source system identifier (default: ibm)

    **Returns:** Customer data from external system
    """
    service = CustomerService(db)
    # Verify customer exists in our system
    customer = service.get_customer(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found in local system",
        )

    integration_service = ExternalIntegrationService()
    result = await integration_service.fetch_customer_from_external_system(str(customer_id), system=system)
    
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=result.get("message", "Failed to fetch from external system"),
        )
    
    return result


# =====================================================================
# Bulk Operations Endpoints
# =====================================================================


@router.post("/bulk/create", response_model=List[schemas.Customer], status_code=status.HTTP_201_CREATED)
def bulk_create_customers(
    customers: List[schemas.CustomerCreate],
    db: Session = Depends(get_db),
) -> List[schemas.Customer]:
    """
    Create multiple customers in bulk.

    **Request Body:** Array of customer objects

    **Returns:** List of created customer objects

    **Note:** If any customer fails validation, the entire operation is rolled back.
    """
    if not customers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one customer is required",
        )

    if len(customers) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 customers can be created in a single bulk operation",
        )

    service = CustomerService(db)
    created_customers = []

    try:
        for customer_data in customers:
            customer = service.create_customer(customer_data)
            created_customers.append(customer)
        return created_customers
    except ValueError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Bulk creation failed: {str(e)}",
        )


@router.get("/export/list")
def export_customers(
    format: str = Query("json", regex="^(json|csv)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=10000),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Export customer data in various formats.

    **Query Parameters:**
    - format: Export format (json or csv) (default: json)
    - skip: Number of records to skip (default: 0)
    - limit: Maximum records to export (default: 1000, max: 10000)

    **Returns:** Exported customer data
    """
    service = CustomerService(db)
    customers = service.get_customers(skip=skip, limit=limit)

    if format.lower() == "csv":
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=[
                "id",
                "customer_id",
                "first_name",
                "last_name",
                "email",
                "phone",
                "address",
                "date_of_birth",
                "created_at",
                "updated_at",
            ],
        )
        writer.writeheader()

        for customer in customers:
            writer.writerow({
                "id": customer.id,
                "customer_id": customer.customer_id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "email": customer.email,
                "phone": customer.phone,
                "address": customer.address,
                "date_of_birth": customer.date_of_birth,
                "created_at": customer.created_at,
                "updated_at": customer.updated_at,
            })

        return {
            "format": "csv",
            "data": output.getvalue(),
            "count": len(customers),
        }

    # Default JSON format
    return {
        "format": "json",
        "data": [customer.__dict__ for customer in customers],
        "count": len(customers),
    }
