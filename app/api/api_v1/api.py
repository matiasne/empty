"""API v1 router."""

from fastapi import APIRouter

from app.api.api_v1.endpoints import accounts, customer_services, customers, transactions

api_router = APIRouter()

api_router.include_router(customers.router, prefix="/customers", tags=["customers"])
api_router.include_router(
    customer_services.router,
    prefix="/customer-services",
    tags=["customer-services"],
)
api_router.include_router(accounts.router, prefix="/accounts", tags=["accounts"])
api_router.include_router(
    transactions.router, prefix="/transactions", tags=["transactions"]
)