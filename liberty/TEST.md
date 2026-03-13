# Liberty JVM Server Testing Guide

## Testing Liberty API Gateway

This guide provides comprehensive testing procedures for the Liberty JVM Server setup.

## Prerequisites

- Liberty server running on port 9080
- FastAPI backend running on port 8000
- PostgreSQL running on port 5432
- curl or Postman for API testing

## 1. Health Check Tests

### 1.1 Liberty Health Check

```bash
curl -X GET http://localhost:9080/health \
  -H "Content-Type: application/json"
```

**Expected Response**:
```json
{
  "status": "UP",
  "service": "Bank Application API",
  "version": "1.0.0",
  "timestamp": 1234567890000,
  "uptime": 12345,
  "memory": {
    "total": 1073741824,
    "used": 536870912,
    "free": 536870912,
    "max": 1073741824
  },
  "jvm": {
    "name": "OpenJ9",
    "version": "11.0.0",
    "vendor": "Eclipse OpenJ9"
  }
}
```

### 1.2 FastAPI Health Check (via Liberty)

```bash
curl -X GET http://localhost:9080/api/v1 \
  -H "Content-Type: application/json"
```

**Expected Response**:
```json
{
  "message": "Welcome to Bank Application Migration",
  "version": "1.0.0",
  "docs": "/docs",
  "redoc": "/redoc"
}
```

## 2. CORS Testing

### 2.1 CORS Preflight Request

```bash
curl -X OPTIONS http://localhost:9080/api/v1/customers \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: GET" \
  -H "Access-Control-Request-Headers: Content-Type" \
  -v
```

**Expected Response Headers**:
```
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, PATCH, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization, Accept, X-Requested-With
Access-Control-Allow-Credentials: true
```

### 2.2 CORS with Different Origins

Test with multiple origin values:

```bash
# Test localhost:3000
curl -X GET http://localhost:9080/api/v1/customers \
  -H "Origin: http://localhost:3000" \
  -v

# Test localhost:3001
curl -X GET http://localhost:9080/api/v1/customers \
  -H "Origin: http://localhost:3001" \
  -v

# Test Docker host
curl -X GET http://localhost:9080/api/v1/customers \
  -H "Origin: http://0.0.0.0:3000" \
  -v
```

All should return 200 OK with appropriate CORS headers.

## 3. Customer API Tests

### 3.1 List Customers

```bash
curl -X GET http://localhost:9080/api/v1/customers \
  -H "Content-Type: application/json"
```

### 3.2 Create Customer

```bash
curl -X POST http://localhost:9080/api/v1/customers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Customer",
    "email": "test@example.com"
  }' \
  -v
```

### 3.3 Get Customer by ID

```bash
curl -X GET http://localhost:9080/api/v1/customers/1 \
  -H "Content-Type: application/json"
```

### 3.4 Update Customer

```bash
curl -X PUT http://localhost:9080/api/v1/customers/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Customer",
    "email": "updated@example.com"
  }' \
  -v
```

### 3.5 Delete Customer

```bash
curl -X DELETE http://localhost:9080/api/v1/customers/1 \
  -v
```

## 4. Accounts API Tests

### 4.1 List Accounts

```bash
curl -X GET http://localhost:9080/api/v1/accounts \
  -H "Content-Type: application/json"
```

### 4.2 Create Account

```bash
curl -X POST http://localhost:9080/api/v1/accounts \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "account_number": "ACC12345",
    "account_type": "checking",
    "balance": 1000.00
  }' \
  -v
```

## 5. Transactions API Tests

### 5.1 List Transactions

```bash
curl -X GET http://localhost:9080/api/v1/transactions \
  -H "Content-Type: application/json"
```

### 5.2 Create Transaction

```bash
curl -X POST http://localhost:9080/api/v1/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": 1,
    "transaction_type": "deposit",
    "amount": 500.00,
    "description": "Test deposit"
  }' \
  -v
```

## 6. Performance Testing

### 6.1 Response Time Benchmark

Test response time for a GET request:

```bash
curl -w "@curl-format.txt" \
  -o /dev/null \
  -s \
  http://localhost:9080/api/v1/customers
```

Create `curl-format.txt`:
```
    time_namelookup:  %{time_namelookup}\n
       time_connect:  %{time_connect}\n
    time_appconnect:  %{time_appconnect}\n
   time_pretransfer:  %{time_pretransfer}\n
      time_redirect:  %{time_redirect}\n
 time_starttransfer:  %{time_starttransfer}\n
                    ----------\n
         time_total:  %{time_total}\n
```

### 6.2 Load Testing

Using Apache Bench (ab):

```bash
# 1000 requests with 10 concurrent connections
ab -n 1000 -c 10 http://localhost:9080/api/v1/customers

# Results should show:
# - Requests per second
# - Time per request
# - Failed requests (should be 0)
```

Using wrk (if installed):

```bash
# 4 threads, 100 connections for 30 seconds
wrk -t4 -c100 -d30s http://localhost:9080/api/v1/customers
```

## 7. Error Handling Tests

### 7.1 Invalid Request

```bash
curl -X GET http://localhost:9080/api/v1/customers/invalid \
  -H "Content-Type: application/json" \
  -v
```

Expected: 422 Unprocessable Entity or similar error response

### 7.2 Not Found

```bash
curl -X GET http://localhost:9080/api/v1/customers/99999 \
  -H "Content-Type: application/json" \
  -v
```

Expected: 404 Not Found

### 7.3 Backend Unavailable

Stop the FastAPI backend, then test:

```bash
docker-compose stop web
curl -X GET http://localhost:9080/api/v1/customers \
  -v
```

Expected: 502 Bad Gateway or similar error

## 8. Browser Testing

### 8.1 React Development Server Test

Start a React app on port 3000:

```bash
# In your React project
npm start
```

Then in browser console, test fetch:

```javascript
fetch('http://localhost:9080/api/v1/customers')
  .then(res => {
    console.log('Status:', res.status);
    console.log('Headers:', res.headers);
    return res.json();
  })
  .then(data => console.log('Data:', data))
  .catch(err => console.error('Error:', err));
```

Expected: Successful response with customer data

### 8.2 Test with Different Origins

Test from different port numbers to verify CORS:

```javascript
// Simulate request from port 3001
const url = new URL('http://localhost:9080/api/v1/customers');
fetch(url, {
  method: 'GET',
  headers: {
    'Content-Type': 'application/json',
  }
})
.then(res => res.json())
.then(data => console.log(data));
```

## 9. Log Analysis

### 9.1 Check Access Logs

```bash
tail -f logs/http_access.log
```

Sample access log format:
```
127.0.0.1 - - [01/Jan/2024:10:00:00 +0000] "GET /api/v1/customers HTTP/1.1" 200 1024 10 "Mozilla/5.0..."
```

### 9.2 Check Liberty Logs

```bash
docker logs <liberty-container-id>
```

### 9.3 Check Console Logs

```bash
tail -f /opt/liberty/usr/servers/defaultServer/logs/console.log
```

## 10. Integration Tests

### 10.1 Complete Customer Workflow

```bash
#!/bin/bash

API="http://localhost:9080/api/v1"

# Create a customer
echo "Creating customer..."
RESPONSE=$(curl -s -X POST $API/customers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com"
  }')

echo "Response: $RESPONSE"
CUSTOMER_ID=$(echo $RESPONSE | grep -oP '(?<="id":)\d+' | head -1)

if [ -z "$CUSTOMER_ID" ]; then
  echo "Failed to create customer"
  exit 1
fi

echo "Created customer with ID: $CUSTOMER_ID"

# Retrieve the customer
echo "Retrieving customer..."
curl -s -X GET $API/customers/$CUSTOMER_ID | jq .

# Update the customer
echo "Updating customer..."
curl -s -X PUT $API/customers/$CUSTOMER_ID \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "email": "jane@example.com"
  }' | jq .

# Delete the customer
echo "Deleting customer..."
curl -s -X DELETE $API/customers/$CUSTOMER_ID

echo "Workflow completed successfully!"
```

## Troubleshooting Tests

### Test 1: Port 9080 Not Accessible

```bash
# Check if Liberty is running
docker ps | grep liberty

# Check port is listening
netstat -an | grep 9080

# Check container logs
docker logs <liberty-container-id>
```

### Test 2: 502 Bad Gateway

```bash
# Check if FastAPI backend is running
curl http://localhost:8000/health

# Check Liberty logs
docker logs <liberty-container-id> | grep "Bad Gateway"

# Check network connectivity
docker exec <liberty-container-id> ping web
```

### Test 3: CORS Errors

```bash
# Verify CORS headers are present
curl -v http://localhost:9080/api/v1/customers \
  -H "Origin: http://localhost:3000"

# Check server.xml for correct CORS configuration
docker exec <liberty-container-id> cat /opt/liberty/usr/servers/defaultServer/server.xml | grep -A5 corsFilter
```

### Test 4: Connection Refused

```bash
# Check if all containers are running
docker-compose ps

# Start all services
docker-compose up -d

# Check inter-container connectivity
docker network ls
docker network inspect <network-name>
```

## Performance Benchmarks

Expected response times (on modern hardware):

- **GET /customers**: < 50ms (average)
- **POST /customers**: < 100ms (average)
- **PUT /customers/{id}**: < 100ms (average)
- **DELETE /customers/{id}**: < 50ms (average)

Expected throughput:

- **Requests per second**: > 100 (on single core)
- **Concurrent connections**: > 50 (without degradation)
- **Memory usage**: < 500MB (baseline)

## Testing Checklist

- [ ] Health check returns 200 OK
- [ ] CORS headers present in all responses
- [ ] GET requests return 200 OK
- [ ] POST requests return 201 or 200
- [ ] PUT requests return 200 OK
- [ ] DELETE requests return 200 OK
- [ ] Invalid requests return 400/422
- [ ] Not found returns 404
- [ ] Backend unavailability handled gracefully
- [ ] Frontend CORS requests work without errors
- [ ] Performance meets benchmarks
- [ ] Logs are being generated properly
- [ ] No errors in console logs
- [ ] Memory usage is stable

## Continuous Testing

For continuous validation, set up a health check cron job:

```bash
#!/bin/bash
# save as check-health.sh

while true; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9080/health)
  
  if [ "$STATUS" != "200" ]; then
    echo "$(date): Liberty health check failed with status $STATUS"
    # Send alert (email, Slack, etc.)
  else
    echo "$(date): Liberty is healthy"
  fi
  
  sleep 60
done
```

Run with cron:
```
*/5 * * * * /path/to/check-health.sh >> /var/log/liberty-health.log 2>&1
```
