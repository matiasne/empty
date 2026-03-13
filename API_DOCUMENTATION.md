# Customer Services REST API Documentation

## Overview

This document provides comprehensive documentation for the Customer Services REST API endpoints. The API facilitates external communication for customer-centric operations within the CBSA application, with support for IBM and third-party integrations.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Currently, the API does not require authentication. In production, implement JWT or OAuth 2.0 as needed.

---

## API Endpoints

### 1. CUSTOMER SERVICES ENDPOINTS

#### 1.1 Create Customer

**POST** `/customer-services/`

Creates a new customer in the system.

**Request Body:**
```json
{
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "address": "123 Main St, USA",
  "date_of_birth": "1990-01-01T00:00:00"
}
```

**Response:**
- **Status:** 201 Created
- **Body:**
```json
{
  "id": 1,
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "address": "123 Main St, USA",
  "date_of_birth": "1990-01-01T00:00:00",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}
```

**Error Responses:**
- **400 Bad Request:** Duplicate customer_id or email
- **422 Unprocessable Entity:** Invalid data format

---

#### 1.2 List Customers

**GET** `/customer-services/`

Lists all customers with pagination support.

**Query Parameters:**
- `skip` (int, optional): Number of records to skip. Default: 0
- `limit` (int, optional): Maximum records to return. Default: 100, Max: 500

**Example:**
```
GET /customer-services/?skip=0&limit=50
```

**Response:**
- **Status:** 200 OK
- **Body:**
```json
[
  {
    "id": 1,
    "customer_id": "CUST001",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "address": "123 Main St, USA",
    "date_of_birth": "1990-01-01T00:00:00",
    "created_at": "2024-01-01T12:00:00",
    "updated_at": "2024-01-01T12:00:00"
  }
]
```

---

#### 1.3 Get Customer by ID

**GET** `/customer-services/{customer_id}`

Retrieves a specific customer by their database ID.

**Path Parameters:**
- `customer_id` (int): The database ID of the customer

**Response:**
- **Status:** 200 OK
- **Body:** Customer object (same structure as Create)

**Error Responses:**
- **404 Not Found:** Customer does not exist

---

#### 1.4 Update Customer

**PUT** `/customer-services/{customer_id}`

Updates an existing customer. Only provided fields are updated.

**Path Parameters:**
- `customer_id` (int): The database ID of the customer

**Request Body:**
```json
{
  "first_name": "Jane",
  "phone": "+9876543210"
}
```

**Response:**
- **Status:** 200 OK
- **Body:** Updated customer object

**Error Responses:**
- **404 Not Found:** Customer does not exist
- **400 Bad Request:** Invalid update data

---

#### 1.5 Delete Customer

**DELETE** `/customer-services/{customer_id}`

Deletes a customer from the system.

**Path Parameters:**
- `customer_id` (int): The database ID of the customer

**Response:**
- **Status:** 204 No Content

**Error Responses:**
- **404 Not Found:** Customer does not exist

---

### 2. SEARCH AND QUERY ENDPOINTS

#### 2.1 Search Customers

**GET** `/customer-services/search/by-term`

Searches customers by name or email.

**Query Parameters:**
- `q` (string, required): Search term (1-100 characters)
- `limit` (int, optional): Maximum results. Default: 100, Max: 500

**Example:**
```
GET /customer-services/search/by-term?q=John&limit=10
```

**Response:**
- **Status:** 200 OK
- **Body:** List of matching customers

---

#### 2.2 Get Customer Profile with Accounts

**GET** `/customer-services/{customer_id}/profile-with-accounts`

Retrieves complete customer profile including all associated accounts.

**Path Parameters:**
- `customer_id` (int): The database ID of the customer

**Response:**
- **Status:** 200 OK
- **Body:**
```json
{
  "id": 1,
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "address": "123 Main St, USA",
  "date_of_birth": "1990-01-01T00:00:00",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00",
  "accounts": [
    {
      "id": 1,
      "account_number": "ACC001",
      "account_type": "CHECKING",
      "balance": "5000.00",
      "status": "ACTIVE",
      "created_at": "2024-01-01T12:00:00"
    }
  ]
}
```

**Error Responses:**
- **404 Not Found:** Customer does not exist

---

### 3. EXTERNAL SYSTEM INTEGRATION ENDPOINTS

#### 3.1 Sync Customer to External System

**POST** `/customer-services/{customer_id}/sync-to-external-system`

Synchronizes customer data to an external system (IBM or other configured systems).

**Path Parameters:**
- `customer_id` (int): The database ID of the customer

**Query Parameters:**
- `system` (string, optional): Target system. Default: "ibm"
  - `ibm`: IBM integrated systems
  - Other systems can be configured

**Response:**
- **Status:** 202 Accepted (for async operation)
- **Body:**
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

**Error Responses:**
- **404 Not Found:** Customer does not exist
- **502 Bad Gateway:** Failed to sync with external system

**Configuration:**
Set the following environment variables:
```
IBM_ENDPOINT=https://ibm.example.com/api
IBM_API_KEY=your-api-key
```

---

#### 3.2 Validate Customer with External System

**POST** `/customer-services/{customer_id}/validate-with-external-system`

Validates customer data against external system rules and compliance requirements.

**Path Parameters:**
- `customer_id` (int): The database ID of the customer

**Query Parameters:**
- `system` (string, optional): Target system for validation. Default: "ibm"

**Response:**
- **Status:** 200 OK
- **Body:**
```json
{
  "status": "success",
  "is_valid": true,
  "message": "Customer validated by IBM system",
  "data": {
    "compliance_status": "APPROVED",
    "risk_score": 0.05
  }
}
```

**Error Responses:**
- **404 Not Found:** Customer does not exist
- **502 Bad Gateway:** Failed to validate with external system

---

#### 3.3 Fetch Customer from External System

**GET** `/customer-services/{customer_id}/fetch-from-external-system`

Retrieves customer data from an external system for verification or synchronization.

**Path Parameters:**
- `customer_id` (int): The database ID of the customer (used for lookup)

**Query Parameters:**
- `system` (string, optional): Source system. Default: "ibm"

**Response:**
- **Status:** 200 OK
- **Body:**
```json
{
  "status": "success",
  "message": "Customer fetched from IBM system",
  "data": {
    "external_id": "IBM-12345",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "account_balance": "50000.00"
  }
}
```

**Error Responses:**
- **404 Not Found:** Customer not found in local or external system
- **502 Bad Gateway:** Failed to fetch from external system

---

### 4. BULK OPERATIONS ENDPOINTS

#### 4.1 Bulk Create Customers

**POST** `/customer-services/bulk/create`

Creates multiple customers in a single operation.

**Request Body:**
```json
[
  {
    "customer_id": "BULK001",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com"
  },
  {
    "customer_id": "BULK002",
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane@example.com"
  }
]
```

**Response:**
- **Status:** 201 Created
- **Body:** List of created customer objects

**Constraints:**
- Minimum: 1 customer
- Maximum: 100 customers per request

**Error Responses:**
- **400 Bad Request:** Empty list or exceeds limit
- **400 Bad Request:** Any customer validation fails (entire operation is rolled back)

---

#### 4.2 Export Customers

**GET** `/customer-services/export/list`

Exports customer data in various formats.

**Query Parameters:**
- `format` (string, optional): Export format. Default: "json"
  - `json`: JSON format
  - `csv`: CSV format
- `skip` (int, optional): Records to skip. Default: 0
- `limit` (int, optional): Maximum records. Default: 1000, Max: 10000

**Example:**
```
GET /customer-services/export/list?format=csv&limit=500
```

**Response (JSON):**
- **Status:** 200 OK
- **Body:**
```json
{
  "format": "json",
  "count": 50,
  "data": [
    {
      "id": 1,
      "customer_id": "CUST001",
      ...
    }
  ]
}
```

**Response (CSV):**
- **Status:** 200 OK
- **Body:**
```json
{
  "format": "csv",
  "count": 50,
  "data": "id,customer_id,first_name,last_name,email,phone,...\n1,CUST001,John,Doe,john@example.com,..."
}
```

---

## HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET, PUT requests |
| 201 | Created | Successful POST request (creating resource) |
| 202 | Accepted | Async operation accepted (e.g., sync to external) |
| 204 | No Content | Successful DELETE request |
| 400 | Bad Request | Invalid request data, validation errors |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable Entity | Invalid JSON schema |
| 502 | Bad Gateway | External system integration error |

---

## Error Response Format

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Data Models

### Customer Object

```typescript
interface Customer {
  id: number;
  customer_id: string;
  first_name: string;
  last_name: string;
  email: string;
  phone?: string;
  address?: string;
  date_of_birth?: string; // ISO 8601 format
  created_at: string; // ISO 8601 format
  updated_at: string; // ISO 8601 format
}
```

### Account Object

```typescript
interface Account {
  id: number;
  account_number: string;
  customer_id: number;
  account_type: string; // CHECKING, SAVINGS, etc.
  balance: string; // Decimal as string
  status: string; // ACTIVE, CLOSED, FROZEN
  created_at: string;
  updated_at: string;
  closed_at?: string;
}
```

---

## External System Integration

### IBM Integration

To enable IBM integration, set the following environment variables:

```bash
IBM_ENDPOINT=https://api.ibm.example.com
IBM_API_KEY=your-api-key
```

**Supported Operations:**
- Sync customer data to IBM system
- Validate customer against IBM rules
- Fetch customer data from IBM system

**Request/Response Format:**
- Content-Type: application/json
- Authentication: Bearer token via Authorization header

---

## Rate Limiting

Currently, no rate limiting is enforced. Implement as needed in production.

---

## Pagination

List endpoints support pagination using `skip` and `limit` query parameters:

```
GET /customer-services/?skip=0&limit=50
```

- `skip`: Number of records to skip (default: 0)
- `limit`: Maximum records to return (default: 100, max: 500)

**Example:**
```
GET /customer-services/?skip=100&limit=50
```

This returns records 100-149.

---

## API Documentation UIs

Interactive API documentation is available at:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Examples

### Example 1: Create and Retrieve Customer

```bash
# Create customer
curl -X POST http://localhost:8000/api/v1/customer-services/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST001",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com"
  }'

# Response
{
  "id": 1,
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": null,
  "address": null,
  "date_of_birth": null,
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}

# Get customer
curl http://localhost:8000/api/v1/customer-services/1
```

### Example 2: Search Customers

```bash
curl "http://localhost:8000/api/v1/customer-services/search/by-term?q=John&limit=10"
```

### Example 3: Sync to External System

```bash
curl -X POST http://localhost:8000/api/v1/customer-services/1/sync-to-external-system \
  -H "Content-Type: application/json" \
  -d '{}' \
  '?system=ibm'
```

### Example 4: Bulk Create Customers

```bash
curl -X POST http://localhost:8000/api/v1/customer-services/bulk/create \
  -H "Content-Type: application/json" \
  -d '[
    {
      "customer_id": "BULK001",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john@example.com"
    },
    {
      "customer_id": "BULK002",
      "first_name": "Jane",
      "last_name": "Smith",
      "email": "jane@example.com"
    }
  ]'
```

### Example 5: Export Customers

```bash
# Export as JSON
curl "http://localhost:8000/api/v1/customer-services/export/list?format=json&limit=100"

# Export as CSV
curl "http://localhost:8000/api/v1/customer-services/export/list?format=csv&limit=100"
```

---

## Best Practices

1. **Pagination:** Always use pagination for list endpoints to avoid performance issues
2. **Error Handling:** Handle all HTTP status codes appropriately in client code
3. **Validation:** Validate data on the client side before sending to API
4. **Bulk Operations:** Use bulk endpoints for multiple operations instead of individual requests
5. **External Integrations:** Implement retry logic for external system calls
6. **Logging:** Log all API interactions for audit and debugging purposes
7. **Caching:** Consider caching customer profiles to reduce database queries

---

## Support and Contact

For API issues, documentation updates, or feature requests, please contact the development team.

---

## Version History

- **1.0.0** (2024-01-01): Initial release
  - Basic CRUD operations
  - Search functionality
  - External system integrations (IBM)
  - Bulk operations
  - Export functionality
