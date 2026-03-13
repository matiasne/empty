# Customer Services REST API - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- pip

### Installation

1. **Clone the repository** (if applicable)
```bash
cd /path/to/project
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your values
```

4. **Setup database**
```bash
alembic upgrade head
```

5. **Start the server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

6. **Access the API**
   - Interactive Docs: http://localhost:8000/docs
   - API: http://localhost:8000/api/v1
   - Health Check: http://localhost:8000/health

---

## 📚 Common Use Cases

### 1. Create a Customer

```bash
curl -X POST http://localhost:8000/api/v1/customer-services/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST001",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "+1234567890"
  }'
```

**Response (201 Created):**
```json
{
  "id": 1,
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "address": null,
  "date_of_birth": null,
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}
```

### 2. List Customers

```bash
curl "http://localhost:8000/api/v1/customer-services/?skip=0&limit=10"
```

### 3. Get Specific Customer

```bash
curl http://localhost:8000/api/v1/customer-services/1
```

### 4. Update Customer

```bash
curl -X PUT http://localhost:8000/api/v1/customer-services/1 \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+9876543210"
  }'
```

### 5. Delete Customer

```bash
curl -X DELETE http://localhost:8000/api/v1/customer-services/1
```

### 6. Search Customers

```bash
curl "http://localhost:8000/api/v1/customer-services/search/by-term?q=John"
```

### 7. Get Customer Profile with Accounts

```bash
curl http://localhost:8000/api/v1/customer-services/1/profile-with-accounts
```

### 8. Sync Customer to IBM

```bash
curl -X POST http://localhost:8000/api/v1/customer-services/1/sync-to-external-system \
  -H "Content-Type: application/json" \
  -d '{}' \
  '?system=ibm'
```

### 9. Bulk Create Customers

```bash
curl -X POST http://localhost:8000/api/v1/customer-services/bulk/create \
  -H "Content-Type: application/json" \
  -d '[
    {
      "customer_id": "BULK001",
      "first_name": "Alice",
      "last_name": "Smith",
      "email": "alice@example.com"
    },
    {
      "customer_id": "BULK002",
      "first_name": "Bob",
      "last_name": "Jones",
      "email": "bob@example.com"
    }
  ]'
```

### 10. Export Customers

```bash
# Export as JSON
curl "http://localhost:8000/api/v1/customer-services/export/list?format=json" > customers.json

# Export as CSV
curl "http://localhost:8000/api/v1/customer-services/export/list?format=csv" > customers.csv
```

---

## 🔑 API Response Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | GET, PUT successful |
| 201 | Created | POST successful |
| 204 | No Content | DELETE successful |
| 400 | Bad Request | Invalid data |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Internal error |

---

## 🛠️ Using with Python

### Using requests library

```python
import requests

# Create customer
response = requests.post(
    'http://localhost:8000/api/v1/customer-services/',
    json={
        'customer_id': 'CUST001',
        'first_name': 'John',
        'last_name': 'Doe',
        'email': 'john@example.com'
    }
)
customer = response.json()
print(customer)

# List customers
response = requests.get('http://localhost:8000/api/v1/customer-services/')
customers = response.json()
print(customers)

# Get specific customer
response = requests.get(f'http://localhost:8000/api/v1/customer-services/{customer["id"]}')
print(response.json())

# Update customer
response = requests.put(
    f'http://localhost:8000/api/v1/customer-services/{customer["id"]}',
    json={'phone': '+9876543210'}
)
print(response.json())

# Delete customer
response = requests.delete(f'http://localhost:8000/api/v1/customer-services/{customer["id"]}')
print(response.status_code)  # 204
```

---

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_customer_services.py

# Run with coverage report
pytest --cov=app tests/

# Run specific test class
pytest tests/test_customer_services.py::TestCustomerServicesCRUD

# Run with verbose output
pytest -v tests/
```

---

## 🔍 Debugging

### Enable debug logging

Set in `.env`:
```
LOG_LEVEL=DEBUG
DEBUG=True
```

### Check API documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Test database connection

```bash
psql postgresql://user:password@localhost:5432/bank_migration
```

### Check server logs

```bash
# View real-time logs if running with --reload
# Or check application logs in production
```

---

## 📋 Environment Variables

Create `.env` file:

```bash
# Required
DATABASE_URL=postgresql://user:password@localhost:5432/bank_migration

# Optional
IBM_ENDPOINT=https://api.ibm.example.com
IBM_API_KEY=your-ibm-api-key

# Application
APP_NAME="Bank Application Migration"
APP_VERSION="1.0.0"
DEBUG=False
LOG_LEVEL=INFO

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
```

---

## 🚨 Common Issues and Solutions

### Issue: Database connection error

**Solution:**
```bash
# Check PostgreSQL is running
psql -U postgres

# Verify DATABASE_URL in .env
# Check database exists
psql -l
```

### Issue: Port 8000 already in use

**Solution:**
```bash
# Use different port
uvicorn app.main:app --reload --port 8001
```

### Issue: Import errors

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.11+
```

### Issue: IBM integration returns 502 Bad Gateway

**Solution:**
```bash
# Check IBM endpoint is configured correctly
echo $IBM_ENDPOINT

# Test connection
curl -H "Authorization: Bearer $IBM_API_KEY" $IBM_ENDPOINT/health

# Check API key is valid
```

---

## 📖 More Information

- **Full API Documentation**: See `API_DOCUMENTATION.md`
- **Implementation Details**: See `IMPLEMENTATION.md`
- **Implementation Summary**: See `CUSTOMER_SERVICES_API_SUMMARY.md`

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Server starts without errors: `uvicorn app.main:app --reload`
- [ ] Health check passes: `curl http://localhost:8000/health`
- [ ] API docs load: http://localhost:8000/docs
- [ ] Can create customer (via Swagger UI or curl)
- [ ] Can list customers
- [ ] Can get specific customer
- [ ] Can update customer
- [ ] Can delete customer
- [ ] Can search customers
- [ ] Tests pass: `pytest tests/test_customer_services.py`

---

## 🎯 Next Steps

1. **Deploy to staging**: Test in staging environment
2. **Configure external systems**: Set IBM_ENDPOINT and IBM_API_KEY
3. **Set up monitoring**: Configure logging and monitoring
4. **Add authentication**: Implement JWT/OAuth if needed
5. **Document for team**: Share API documentation with team members

---

## 📞 Support

If you encounter issues:

1. Check logs for detailed error messages
2. Review `API_DOCUMENTATION.md` for endpoint details
3. Check test cases in `tests/test_customer_services.py` for usage examples
4. Verify environment variables are set correctly
5. Ensure database is accessible

---

## 🎉 You're Ready!

The Customer Services API is now running and ready to use. Start making API calls and integrating with your application!

**Happy coding! 🚀**
