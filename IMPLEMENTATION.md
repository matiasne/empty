# Customer Services REST API Implementation

## Overview

This document describes the implementation of the Customer Services REST API for the CBSA application. The implementation provides comprehensive CRUD operations, search functionality, and integration with external systems like IBM.

## Architecture

### Directory Structure

```
app/
├── api/
│   └── api_v1/
│       ├── api.py                      # Main API router
│       └── endpoints/
│           ├── customer_services.py    # Customer Services endpoints (NEW)
│           ├── customers.py            # Legacy customer endpoints
│           ├── accounts.py             # Account endpoints
│           └── transactions.py         # Transaction endpoints
├── core/
│   ├── customers.py                    # Customer business logic
│   ├── accounts.py                     # Account business logic (NEW)
│   ├── transactions.py                 # Transaction business logic (NEW)
│   └── integrations.py                 # External integrations (NEW)
├── models/
│   ├── customer.py                     # Customer SQLAlchemy model
│   ├── account.py                      # Account model
│   └── transaction.py                  # Transaction model
├── schemas/
│   ├── customer.py                     # Customer Pydantic schemas
│   ├── account.py                      # Account schemas
│   └── transaction.py                  # Transaction schemas
├── database.py                         # Database configuration
├── config.py                           # Application settings
└── main.py                             # FastAPI application entry point
```

## Key Components

### 1. ExternalIntegrationService (`app/core/integrations.py`)

Handles integration with external systems:

**Methods:**
- `sync_customer_to_external_system()`: Sync customer data to external systems
- `fetch_customer_from_external_system()`: Fetch customer data from external systems
- `validate_customer_with_external_system()`: Validate customer against external rules

**Features:**
- Async HTTP client for non-blocking operations
- Configurable endpoints via environment variables
- Error handling and logging
- Support for multiple external systems

### 2. CustomerService (`app/core/customers.py`)

Business logic for customer operations:

**CRUD Methods:**
- `create_customer()`: Create new customer with validation
- `get_customer()`: Retrieve customer by ID
- `get_customers()`: List customers with pagination
- `update_customer()`: Update customer fields
- `delete_customer()`: Delete customer

**Additional Methods:**
- `search_customers()`: Search by name or email
- `get_customer_with_accounts()`: Get customer with associated accounts

### 3. Customer Services Endpoints (`app/api/api_v1/endpoints/customer_services.py`)

REST endpoints for external communication:

**CRUD Endpoints:**
- `POST /customer-services/` - Create customer
- `GET /customer-services/` - List customers
- `GET /customer-services/{id}` - Get specific customer
- `PUT /customer-services/{id}` - Update customer
- `DELETE /customer-services/{id}` - Delete customer

**Search Endpoints:**
- `GET /customer-services/search/by-term` - Search customers
- `GET /customer-services/{id}/profile-with-accounts` - Get profile with accounts

**Integration Endpoints:**
- `POST /customer-services/{id}/sync-to-external-system` - Sync to external system
- `POST /customer-services/{id}/validate-with-external-system` - Validate externally
- `GET /customer-services/{id}/fetch-from-external-system` - Fetch from external system

**Bulk Operations:**
- `POST /customer-services/bulk/create` - Create multiple customers
- `GET /customer-services/export/list` - Export customers (JSON/CSV)

## REST Standards Implementation

### HTTP Methods

- **POST**: Create new resources (201 Created)
- **GET**: Retrieve resources (200 OK)
- **PUT**: Update existing resources (200 OK)
- **DELETE**: Remove resources (204 No Content)

### HTTP Status Codes

| Code | Usage |
|------|-------|
| 200 | Successful GET/PUT |
| 201 | Successful POST (creation) |
| 202 | Accepted async operation |
| 204 | Successful DELETE |
| 400 | Bad Request (validation errors) |
| 404 | Not Found |
| 422 | Unprocessable Entity |
| 502 | Bad Gateway (external system error) |

### Request/Response Format

**Request:**
```json
{
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com"
}
```

**Response:**
```json
{
  "id": 1,
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}
```

## Features Implemented

### ✅ CRUD Operations

- Create customers with validation
- Read customers by ID or list all
- Update customer information (partial updates)
- Delete customers
- Proper HTTP status codes for all operations

### ✅ Data Validation

- Email uniqueness
- Customer ID uniqueness
- Required field validation via Pydantic
- Custom validation in service layer

### ✅ Search and Query

- Full-text search by name or email
- Pagination support (skip, limit)
- Case-insensitive searches

### ✅ External System Integration

- IBM system integration
- Async HTTP operations
- Customer sync to external systems
- Customer validation against external rules
- Fetch customer data from external systems
- Configurable via environment variables

### ✅ Bulk Operations

- Bulk create customers (up to 100 at once)
- Atomic operations with rollback on error
- Export data in JSON and CSV formats

### ✅ Advanced Features

- Customer profile with accounts
- Search by term (name or email)
- Pagination for large datasets
- Error handling with meaningful messages
- Structured logging

## Configuration

### Environment Variables

Add to `.env` file:

```bash
# Application
APP_NAME="Bank Application Migration"
APP_VERSION="1.0.0"
DEBUG=True
SECRET_KEY="your-secret-key"

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/bank_migration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bank_migration
DB_USER=postgres
DB_PASSWORD=password

# External Integrations
IBM_ENDPOINT=https://api.ibm.example.com
IBM_API_KEY=your-ibm-api-key

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000"]

# Logging
LOG_LEVEL=INFO
```

## Database Schema

### Customers Table

```sql
CREATE TABLE customers (
  id INTEGER PRIMARY KEY,
  customer_id VARCHAR(50) UNIQUE NOT NULL,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  phone VARCHAR(20),
  address TEXT,
  date_of_birth DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Accounts Table

```sql
CREATE TABLE accounts (
  id INTEGER PRIMARY KEY,
  account_number VARCHAR(20) UNIQUE NOT NULL,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  account_type VARCHAR(50) NOT NULL,
  balance NUMERIC(15, 2) DEFAULT 0.00,
  status VARCHAR(20) DEFAULT 'ACTIVE',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  closed_at DATETIME
);
```

## Testing

### Test Coverage

Tests are located in `tests/test_customer_services.py`:

- CRUD operations (create, read, update, delete)
- Search functionality
- Profile retrieval
- Bulk operations
- Export functionality
- HTTP status code validation
- Error handling

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_customer_services.py

# Run with coverage
pytest --cov=app tests/

# Run specific test class
pytest tests/test_customer_services.py::TestCustomerServicesCRUD
```

## API Documentation

Two forms of interactive documentation are automatically generated:

1. **Swagger UI**: http://localhost:8000/docs
2. **ReDoc**: http://localhost:8000/redoc

Documentation is automatically updated from endpoint docstrings and type hints.

## External System Integration Details

### IBM Integration

**Configuration:**
```
IBM_ENDPOINT=https://api.ibm.example.com
IBM_API_KEY=your-api-key
```

**Sync Operation:**
```
POST /customer-services/{id}/sync-to-external-system?system=ibm
```

**Response:**
```json
{
  "status": "success",
  "message": "Customer synced to IBM system",
  "data": {
    "external_id": "IBM-12345",
    "sync_timestamp": "2024-01-01T12:00:00"
  }
}
```

### Adding New External Systems

To add a new external system (e.g., SAP):

1. **Add configuration** in `config.py`:
```python
SAP_ENDPOINT: Optional[str] = None
SAP_API_KEY: Optional[str] = None
```

2. **Add integration method** in `integrations.py`:
```python
async def _sync_to_sap(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
    # Implementation
    pass
```

3. **Update sync method** to handle new system:
```python
if system.lower() == "sap":
    return await self._sync_to_sap(customer_data)
```

## Performance Considerations

### Pagination

Always use pagination for list endpoints:
```
GET /customer-services/?skip=0&limit=100
```

### Indexing

Database indexes are created on:
- `customer_id` (unique)
- `email` (unique)
- `id` (primary key)

For search operations, add indexes on name fields:
```sql
CREATE INDEX idx_customers_first_name ON customers(first_name);
CREATE INDEX idx_customers_last_name ON customers(last_name);
```

### Caching

Consider implementing caching for:
- Frequently accessed customers
- Profile data with accounts
- Search results

## Security Considerations

1. **Validation**: All inputs are validated using Pydantic
2. **SQL Injection**: SQLAlchemy ORM prevents SQL injection
3. **Email Validation**: Email fields use Pydantic EmailStr
4. **Unique Constraints**: Database enforces unique constraints
5. **CORS**: CORS middleware configurable via environment variables
6. **Sensitive Data**: Never log passwords or API keys

## Error Handling

Comprehensive error handling:

```python
try:
    # Operation
except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))
except Exception as e:
    logger.error(f"Error: {str(e)}")
    raise HTTPException(status_code=500, detail="Internal Server Error")
```

## Logging

Structured logging via `structlog`:

```python
import logging

logger = logging.getLogger(__name__)
logger.info("Customer created", extra={"customer_id": customer.id})
logger.error("Sync failed", extra={"error": str(e)})
```

## Deployment

### Docker

Build and run with Docker:

```bash
# Build image
docker build -t customer-services .

# Run container
docker run -p 8000:8000 customer-services
```

### Environment Setup

```bash
# Copy environment file
cp .env.example .env

# Update with your values
nano .env

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Monitoring

### Health Check Endpoint

```
GET /health
```

Response:
```json
{
  "status": "healthy",
  "service": "Bank Application Migration"
}
```

### Logging Levels

Configure via `LOG_LEVEL` environment variable:
- DEBUG: Detailed information
- INFO: General information
- WARNING: Warning messages
- ERROR: Error messages
- CRITICAL: Critical errors

## Future Enhancements

1. **Authentication**: Implement JWT/OAuth 2.0
2. **Rate Limiting**: Add rate limiting per API key
3. **Webhooks**: Support webhooks for external system events
4. **Caching**: Implement Redis caching
5. **Batch Sync**: Schedule periodic syncs to external systems
6. **Audit Trail**: Complete audit logging of all changes
7. **API Versioning**: Support multiple API versions
8. **GraphQL**: Add GraphQL endpoint alongside REST

## Troubleshooting

### Database Connection Issues

```bash
# Test database connection
psql postgresql://user:password@localhost:5432/bank_migration

# Check migrations
alembic current
alembic history
```

### External System Connection Issues

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check environment variables:
```bash
echo $IBM_ENDPOINT
echo $IBM_API_KEY
```

## Contributing

When adding new endpoints:

1. Create the endpoint in appropriate file in `endpoints/`
2. Add business logic in `core/`
3. Add Pydantic schemas in `schemas/`
4. Add tests in `tests/`
5. Update API documentation
6. Ensure proper HTTP status codes
7. Add error handling
8. Add logging

## Conclusion

The Customer Services REST API provides a robust, well-tested foundation for customer-centric operations with comprehensive external system integration capabilities.
