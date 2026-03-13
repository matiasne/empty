"""External integrations for customer services."""

import logging
from typing import Any, Dict, Optional

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class ExternalIntegrationService:
    """Service for handling external integrations with IBM and third-party tools."""

    def __init__(self, timeout: int = 30):
        """Initialize integration service."""
        self.timeout = timeout
        self.ibm_endpoint = settings.IBM_ENDPOINT or ""
        self.ibm_api_key = settings.IBM_API_KEY or ""

    async def sync_customer_to_external_system(
        self, customer_data: Dict[str, Any], system: str = "ibm"
    ) -> Dict[str, Any]:
        """
        Sync customer data to external system.

        Args:
            customer_data: Customer data to sync
            system: Target system ('ibm' or third-party identifier)

        Returns:
            Response from external system
        """
        try:
            if system.lower() == "ibm":
                return await self._sync_to_ibm(customer_data)
            else:
                logger.warning(f"Unknown external system: {system}")
                return {"status": "warning", "message": f"System {system} not configured"}
        except Exception as e:
            logger.error(f"Failed to sync customer to {system}: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def _sync_to_ibm(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync customer data to IBM system."""
        if not self.ibm_endpoint:
            logger.warning("IBM endpoint not configured")
            return {
                "status": "warning",
                "message": "IBM integration not configured",
            }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = {
                    "Authorization": f"Bearer {self.ibm_api_key}",
                    "Content-Type": "application/json",
                }
                response = await client.post(
                    f"{self.ibm_endpoint}/customers",
                    json=customer_data,
                    headers=headers,
                )
                response.raise_for_status()
                return {
                    "status": "success",
                    "message": "Customer synced to IBM system",
                    "data": response.json(),
                }
        except httpx.HTTPError as e:
            logger.error(f"IBM API error: {str(e)}")
            return {"status": "error", "message": f"IBM API error: {str(e)}"}

    async def fetch_customer_from_external_system(
        self, customer_id: str, system: str = "ibm"
    ) -> Dict[str, Any]:
        """
        Fetch customer data from external system.

        Args:
            customer_id: Customer identifier
            system: Target system

        Returns:
            Customer data from external system
        """
        try:
            if system.lower() == "ibm":
                return await self._fetch_from_ibm(customer_id)
            else:
                logger.warning(f"Unknown external system: {system}")
                return {"status": "warning", "message": f"System {system} not configured"}
        except Exception as e:
            logger.error(f"Failed to fetch customer from {system}: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def _fetch_from_ibm(self, customer_id: str) -> Dict[str, Any]:
        """Fetch customer data from IBM system."""
        if not self.ibm_endpoint:
            logger.warning("IBM endpoint not configured")
            return {
                "status": "warning",
                "message": "IBM integration not configured",
            }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = {
                    "Authorization": f"Bearer {self.ibm_api_key}",
                    "Content-Type": "application/json",
                }
                response = await client.get(
                    f"{self.ibm_endpoint}/customers/{customer_id}",
                    headers=headers,
                )
                response.raise_for_status()
                return {
                    "status": "success",
                    "message": "Customer fetched from IBM system",
                    "data": response.json(),
                }
        except httpx.HTTPError as e:
            logger.error(f"IBM API error: {str(e)}")
            return {"status": "error", "message": f"IBM API error: {str(e)}"}

    async def validate_customer_with_external_system(
        self, customer_data: Dict[str, Any], system: str = "ibm"
    ) -> Dict[str, Any]:
        """
        Validate customer data with external system.

        Args:
            customer_data: Customer data to validate
            system: Target system

        Returns:
            Validation result
        """
        try:
            if system.lower() == "ibm":
                return await self._validate_with_ibm(customer_data)
            else:
                logger.warning(f"Unknown external system: {system}")
                return {
                    "status": "warning",
                    "is_valid": True,
                    "message": f"System {system} not configured",
                }
        except Exception as e:
            logger.error(f"Failed to validate customer with {system}: {str(e)}")
            return {"status": "error", "is_valid": False, "message": str(e)}

    async def _validate_with_ibm(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate customer data with IBM system."""
        if not self.ibm_endpoint:
            logger.warning("IBM endpoint not configured")
            return {
                "status": "warning",
                "is_valid": True,
                "message": "IBM integration not configured",
            }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = {
                    "Authorization": f"Bearer {self.ibm_api_key}",
                    "Content-Type": "application/json",
                }
                response = await client.post(
                    f"{self.ibm_endpoint}/validate/customer",
                    json=customer_data,
                    headers=headers,
                )
                response.raise_for_status()
                return {
                    "status": "success",
                    "is_valid": response.json().get("is_valid", True),
                    "message": "Customer validated by IBM system",
                    "data": response.json(),
                }
        except httpx.HTTPError as e:
            logger.error(f"IBM API error: {str(e)}")
            return {
                "status": "error",
                "is_valid": False,
                "message": f"IBM API error: {str(e)}",
            }
