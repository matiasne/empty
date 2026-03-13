"""Test cases for Customer Services API endpoints."""

import json
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models.account import Account
from app.models.customer import Customer
from app.models.transaction import Transaction

# In-memory SQLite database for testing
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override get_db for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


Base.metadata.create_all(bind=engine)
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


class TestCustomerServicesCRUD:
    """Test CRUD operations for customer services."""

    def test_create_customer(self):
        """Test creating a customer."""
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "+1234567890",
            "address": "123 Main St, USA",
        }

        response = client.post("/api/v1/customer-services/", json=customer_data)
        assert response.status_code == 201
        data = response.json()
        assert data["customer_id"] == "CUST001"
        assert data["first_name"] == "John"
        assert data["email"] == "john.doe@example.com"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_customer_duplicate_email(self):
        """Test creating a customer with duplicate email."""
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
        }

        # Create first customer
        client.post("/api/v1/customer-services/", json=customer_data)

        # Try to create another with same email
        customer_data2 = {
            "customer_id": "CUST002",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "john.doe@example.com",
        }

        response = client.post("/api/v1/customer-services/", json=customer_data2)
        assert response.status_code == 400

    def test_list_customers(self):
        """Test listing customers."""
        # Create some customers
        for i in range(3):
            customer_data = {
                "customer_id": f"CUST{i:03d}",
                "first_name": f"Customer{i}",
                "last_name": "Test",
                "email": f"customer{i}@example.com",
            }
            client.post("/api/v1/customer-services/", json=customer_data)

        response = client.get("/api/v1/customer-services/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

    def test_get_customer(self):
        """Test getting a specific customer."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
        }
        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        # Get the customer
        response = client.get(f"/api/v1/customer-services/{customer_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == customer_id
        assert data["customer_id"] == "CUST001"

    def test_get_customer_not_found(self):
        """Test getting a non-existent customer."""
        response = client.get("/api/v1/customer-services/99999")
        assert response.status_code == 404

    def test_update_customer(self):
        """Test updating a customer."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
        }
        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        # Update the customer
        update_data = {
            "first_name": "Jane",
            "phone": "+1234567890",
        }
        response = client.put(f"/api/v1/customer-services/{customer_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "Jane"
        assert data["phone"] == "+1234567890"
        assert data["email"] == "john.doe@example.com"

    def test_delete_customer(self):
        """Test deleting a customer."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
        }
        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        # Delete the customer
        response = client.delete(f"/api/v1/customer-services/{customer_id}")
        assert response.status_code == 204

        # Verify deletion
        response = client.get(f"/api/v1/customer-services/{customer_id}")
        assert response.status_code == 404


class TestCustomerServicesSearch:
    """Test search functionality."""

    def test_search_customers_by_name(self):
        """Test searching customers by name."""
        # Create customers
        customers_data = [
            {
                "customer_id": "CUST001",
                "first_name": "John",
                "last_name": "Doe",
                "email": "john@example.com",
            },
            {
                "customer_id": "CUST002",
                "first_name": "Jane",
                "last_name": "Doe",
                "email": "jane@example.com",
            },
            {
                "customer_id": "CUST003",
                "first_name": "Bob",
                "last_name": "Smith",
                "email": "bob@example.com",
            },
        ]

        for customer_data in customers_data:
            client.post("/api/v1/customer-services/", json=customer_data)

        # Search for John
        response = client.get("/api/v1/customer-services/search/by-term?q=John")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(c["first_name"] == "John" for c in data)

    def test_search_customers_by_email(self):
        """Test searching customers by email."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }
        client.post("/api/v1/customer-services/", json=customer_data)

        # Search by email
        response = client.get("/api/v1/customer-services/search/by-term?q=john@example.com")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(c["email"] == "john@example.com" for c in data)


class TestCustomerServicesProfile:
    """Test customer profile endpoints."""

    def test_get_customer_profile_with_accounts(self):
        """Test getting customer profile with accounts."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }
        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        # Get profile
        response = client.get(f"/api/v1/customer-services/{customer_id}/profile-with-accounts")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == customer_id
        assert "accounts" in data
        assert isinstance(data["accounts"], list)


class TestCustomerServicesBulkOperations:
    """Test bulk operations."""

    def test_bulk_create_customers(self):
        """Test bulk creating customers."""
        customers_data = [
            {
                "customer_id": "BULK001",
                "first_name": "Bulk1",
                "last_name": "Test",
                "email": "bulk1@example.com",
            },
            {
                "customer_id": "BULK002",
                "first_name": "Bulk2",
                "last_name": "Test",
                "email": "bulk2@example.com",
            },
            {
                "customer_id": "BULK003",
                "first_name": "Bulk3",
                "last_name": "Test",
                "email": "bulk3@example.com",
            },
        ]

        response = client.post("/api/v1/customer-services/bulk/create", json=customers_data)
        assert response.status_code == 201
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 3

    def test_bulk_create_empty_list(self):
        """Test bulk creating with empty list."""
        response = client.post("/api/v1/customer-services/bulk/create", json=[])
        assert response.status_code == 400

    def test_bulk_create_exceeds_limit(self):
        """Test bulk creating exceeds limit."""
        customers_data = [
            {
                "customer_id": f"BULK{i:03d}",
                "first_name": f"Bulk{i}",
                "last_name": "Test",
                "email": f"bulk{i}@example.com",
            }
            for i in range(101)
        ]

        response = client.post("/api/v1/customer-services/bulk/create", json=customers_data)
        assert response.status_code == 400


class TestCustomerServicesExport:
    """Test export functionality."""

    def test_export_customers_json(self):
        """Test exporting customers in JSON format."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }
        client.post("/api/v1/customer-services/", json=customer_data)

        # Export
        response = client.get("/api/v1/customer-services/export/list?format=json")
        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "json"
        assert "data" in data
        assert "count" in data

    def test_export_customers_csv(self):
        """Test exporting customers in CSV format."""
        # Create a customer
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }
        client.post("/api/v1/customer-services/", json=customer_data)

        # Export
        response = client.get("/api/v1/customer-services/export/list?format=csv")
        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "csv"
        assert "data" in data
        assert "count" in data
        # CSV should contain header row
        assert "customer_id" in data["data"]


class TestCustomerServicesHTTPStatus:
    """Test HTTP status codes."""

    def test_create_returns_201(self):
        """Test that create returns 201 Created."""
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }

        response = client.post("/api/v1/customer-services/", json=customer_data)
        assert response.status_code == 201

    def test_delete_returns_204(self):
        """Test that delete returns 204 No Content."""
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }

        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        response = client.delete(f"/api/v1/customer-services/{customer_id}")
        assert response.status_code == 204

    def test_get_returns_200(self):
        """Test that get returns 200 OK."""
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }

        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        response = client.get(f"/api/v1/customer-services/{customer_id}")
        assert response.status_code == 200

    def test_list_returns_200(self):
        """Test that list returns 200 OK."""
        response = client.get("/api/v1/customer-services/")
        assert response.status_code == 200

    def test_update_returns_200(self):
        """Test that update returns 200 OK."""
        customer_data = {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
        }

        create_response = client.post("/api/v1/customer-services/", json=customer_data)
        customer_id = create_response.json()["id"]

        update_data = {"first_name": "Jane"}
        response = client.put(f"/api/v1/customer-services/{customer_id}", json=update_data)
        assert response.status_code == 200
