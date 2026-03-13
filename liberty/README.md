# Liberty JVM Server Configuration

## Overview

This directory contains the configuration and deployment files for IBM OpenLiberty JVM Server that serves as the API gateway and reverse proxy for the Bank Application Migration REST API.

## Architecture

The Liberty JVM Server acts as:
- **API Gateway**: Entry point for all REST API requests
- **Reverse Proxy**: Forwards requests to the FastAPI backend (running on port 8000)
- **CORS Handler**: Manages Cross-Origin Resource Sharing for React and other modern UI frameworks
- **Security Layer**: Provides SSL/TLS termination and request validation
- **Load Balancer**: Can be configured to distribute requests across multiple backend instances

## Components

### Configuration Files

- **server.xml**: Main Liberty server configuration
  - Feature management
  - HTTP endpoint configuration (ports 9080, 9443)
  - CORS settings
  - Application deployment configuration
  - Security constraints
  - Performance tuning parameters

- **jvm.options**: JVM tuning parameters
  - Heap memory settings (-Xmx1024m, -Xms512m)
  - Garbage collection configuration (G1GC)
  - Performance optimizations

- **bootstrap.properties**: Bootstrap configuration
  - Server name and directories
  - Startup configuration
  - Feature installation settings

- **env.xml**: Environment-specific variables
  - Database connection details
  - API backend configuration
  - CORS origin settings
  - Feature flags

- **web.xml**: Web application deployment descriptor
  - CORS filter configuration
  - Character encoding filter
  - Session management
  - Security constraints
  - Error page mappings

### Application Code

- **ReverseProxyServlet.java**: Reverse proxy servlet
  - Handles HTTP requests (GET, POST, PUT, DELETE, PATCH, OPTIONS)
  - Forwards requests to FastAPI backend
  - Manages request/response headers
  - Handles CORS preflight requests
  - Provides error handling and logging

### Build Configuration

- **pom.xml**: Maven build configuration
  - Dependencies management
  - Jakarta EE 9.0 compliance
  - Liberty Maven plugin integration
  - Testing framework setup

- **Dockerfile**: Docker container image
  - Based on IBM Semeru Runtime
  - Installs OpenLiberty
  - Configures Liberty features
  - Sets up security and permissions

## Quick Start

### Development Environment

#### Using Docker Compose (Recommended)

1. Build and start all services:
```bash
docker-compose up --build
```

2. Liberty Server will be available at:
   - API Proxy: http://localhost:9080/api/v1/
   - Backend API: http://localhost:8000/

3. Test the API through Liberty:
```bash
curl -X GET http://localhost:9080/api/v1/customers
```

#### Local Development

1. Install Liberty runtime:
```bash
# Using Liberty Maven plugin
mvn clean install -f liberty/pom.xml
mvn liberty:install-feature -f liberty/pom.xml
```

2. Build the WAR file:
```bash
mvn clean package -f liberty/pom.xml
```

3. Copy the WAR to Liberty apps directory:
```bash
cp liberty/target/api.war $LIBERTY_HOME/usr/servers/defaultServer/apps/
```

4. Start Liberty server:
```bash
server run defaultServer
```

### Production Deployment

#### Kubernetes Deployment

The Liberty Docker image can be deployed to Kubernetes. Example deployment manifest:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: liberty-api-gateway
spec:
  replicas: 3
  selector:
    matchLabels:
      app: liberty-api
  template:
    metadata:
      labels:
        app: liberty-api
    spec:
      containers:
      - name: liberty
        image: bank-app/liberty-api-gateway:1.0.0
        ports:
        - containerPort: 9080
        - containerPort: 9443
        env:
        - name: BACKEND_HOST
          value: "fastapi-backend"
        - name: BACKEND_PORT
          value: "8000"
        livenessProbe:
          httpGet:
            path: /health
            port: 9080
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 9080
          initialDelaySeconds: 20
          periodSeconds: 5
```

## Features Enabled

### Core Features
- **webProfile-9.0**: Complete Jakarta EE 9.0 web profile
- **restConnector-2.0**: REST connector support
- **corsFilter-1.0**: CORS support for cross-origin requests
- **transportSecurity-1.0**: SSL/TLS support

### Optional Features (can be enabled in server.xml)
- **sessionCache-1.0**: Distributed session caching
- **microProfile-5.0**: MicroProfile specifications
- **monitoring-1.0**: Server monitoring and metrics

## Configuration Details

### CORS Configuration

The server is configured to accept requests from:
- http://localhost:3000 (React dev server)
- http://localhost:3001 (Alternative React dev server)
- http://0.0.0.0:3000 (Docker host)

To modify CORS origins, edit `server.xml`:
```xml
<corsFilter id="corsFilter"
            allowedOrigins="http://localhost:3000,http://localhost:3001"
            ... />
```

### API Paths

All requests to `http://liberty:9080/api/v1/*` are forwarded to `http://fastapi-backend:8000/api/v1/*`

Example requests:
- GET `/api/v1/customers` → FastAPI GET `/api/v1/customers`
- POST `/api/v1/customers` → FastAPI POST `/api/v1/customers`
- PUT `/api/v1/customers/{id}` → FastAPI PUT `/api/v1/customers/{id}`
- DELETE `/api/v1/customers/{id}` → FastAPI DELETE `/api/v1/customers/{id}`

### Security Settings

- HTTP/2 support enabled
- HTTPS/TLS configuration available
- Request timeout: 30 seconds
- Session timeout: 30 minutes
- Cookie flags: HttpOnly, Secure
- CORS preflight caching supported

## Monitoring and Logs

### Log Files

Logs are located in: `/opt/liberty/usr/servers/defaultServer/logs/`

Key log files:
- `console.log`: Server startup and general logs
- `http_access.log`: HTTP access logs
- `messages.log`: Application messages

### Health Check

The server provides a health endpoint at: `http://localhost:9080/health`

Response:
```json
{
  "status": "UP",
  "checks": [...]
}
```

### Monitoring

Enable Liberty monitoring by adding to `server.xml`:
```xml
<feature>monitoring-1.0</feature>
```

Metrics available at: `http://localhost:9080/metrics`

## Troubleshooting

### Liberty Server Won't Start

1. Check logs:
```bash
docker logs <container-id>
```

2. Verify backend is running:
```bash
curl -f http://localhost:8000/health
```

3. Check configuration syntax:
```bash
docker exec <container-id> server validate defaultServer
```

### CORS Issues

If frontend requests are failing with CORS errors:

1. Verify CORS origins in `server.xml`
2. Check that request headers match `allowHeaders`
3. Ensure browser is sending `Origin` header
4. Review `http_access.log` for actual requests

### Performance Issues

1. Check memory usage:
```bash
docker stats <container-id>
```

2. Increase heap size in `jvm.options`:
```properties
-Xmx2048m
-Xms1024m
```

3. Review request timing logs:
```bash
tail -f logs/messages.log | grep "Request:"
```

## API Examples

### List Customers

```bash
curl -X GET http://localhost:9080/api/v1/customers \
  -H "Content-Type: application/json"
```

### Create Customer

```bash
curl -X POST http://localhost:9080/api/v1/customers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com"
  }'
```

### Update Customer

```bash
curl -X PUT http://localhost:9080/api/v1/customers/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "email": "jane@example.com"
  }'
```

### Delete Customer

```bash
curl -X DELETE http://localhost:9080/api/v1/customers/1
```

## Performance Tuning

### Default Configuration

- Max threads: 100
- Core threads: 20
- Queue size: 200
- Keep-alive time: 60 seconds

### For High-Load Environments

1. Increase thread pool in `server.xml`:
```xml
<threadPool coreSize="50"
            maxSize="500"
            keepAliveTime="60s"
            queueSize="1000" />
```

2. Adjust JVM heap in `jvm.options`:
```properties
-Xmx4096m
-Xms2048m
-XX:MaxGCPauseMillis=100
```

3. Enable compression in `server.xml`:
```xml
<webContainer enableHttpCompression="true"
              compressionLevel="9" />
```

## Integration with React

The Liberty server is pre-configured to support React applications:

1. **CORS Headers**: All necessary headers are configured
2. **Static Content**: Can serve static files if needed
3. **API Proxy**: All `/api/v1/*` requests are proxied to FastAPI
4. **WebSocket**: Can be enabled for real-time features

Example React fetch:
```javascript
fetch('http://localhost:9080/api/v1/customers')
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error('Error:', error));
```

## License

This configuration is part of the Bank Application Migration project.
