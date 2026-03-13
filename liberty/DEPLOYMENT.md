# Liberty JVM Server Deployment Guide

## Table of Contents

1. [Development Deployment](#development-deployment)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Monitoring and Maintenance](#monitoring-and-maintenance)
6. [Troubleshooting](#troubleshooting)

## Development Deployment

### Prerequisites

- Java 11 or higher
- Maven 3.6 or higher
- OpenLiberty 23.0 or higher

### Local Installation

1. **Set up Liberty Home**:
```bash
export LIBERTY_HOME=/path/to/liberty
export PATH=$PATH:$LIBERTY_HOME/bin
```

2. **Build the application**:
```bash
cd liberty
./build.sh
```

3. **Start Liberty server**:
```bash
server run defaultServer
```

4. **Verify startup**:
```bash
curl http://localhost:9080/health
```

### Using Docker Compose (Recommended)

1. **Start all services**:
```bash
docker-compose up --build
```

2. **Access the services**:
   - Liberty API Gateway: http://localhost:9080/api/v1
   - FastAPI Backend: http://localhost:8000
   - PostgreSQL: localhost:5432
   - Redis: localhost:6379

3. **View logs**:
```bash
# Liberty logs
docker-compose logs liberty

# FastAPI logs
docker-compose logs web

# Database logs
docker-compose logs db
```

4. **Stop services**:
```bash
docker-compose down
```

## Production Deployment

### System Requirements

- **CPU**: Minimum 2 cores (4 cores recommended)
- **Memory**: Minimum 2GB RAM (4GB recommended)
- **Disk**: Minimum 5GB free space
- **Java**: Oracle Java 11+ or OpenJDK 11+
- **OS**: Linux (CentOS 7+, Ubuntu 18.04+), Windows Server 2016+

### Installation Steps

1. **Create service user**:
```bash
sudo useradd -m -s /bin/false liberty
```

2. **Download and install Liberty**:
```bash
cd /opt
sudo wget https://github.com/OpenLiberty/open-liberty/releases/download/23.0.0.11/openliberty-23.0.0.11.zip
sudo unzip -q openliberty-23.0.0.11.zip
sudo chown -R liberty:liberty /opt/ol
```

3. **Copy configuration**:
```bash
sudo cp liberty/server.xml /opt/ol/usr/servers/defaultServer/
sudo cp liberty/jvm.options /opt/ol/usr/servers/defaultServer/
sudo cp liberty/bootstrap.properties /opt/ol/usr/servers/defaultServer/
sudo chown -R liberty:liberty /opt/ol/usr/servers/defaultServer
```

4. **Build and deploy WAR**:
```bash
cd liberty
./build.sh
sudo cp apps/api.war /opt/ol/usr/servers/defaultServer/apps/
sudo chown liberty:liberty /opt/ol/usr/servers/defaultServer/apps/api.war
```

5. **Create systemd service**:

Create `/etc/systemd/system/liberty.service`:
```ini
[Unit]
Description=IBM OpenLiberty Server
After=network.target

[Service]
Type=simple
User=liberty
Group=liberty
WorkingDirectory=/opt/ol/usr/servers/defaultServer
Environment="JAVA_HOME=/usr/lib/jvm/java-11-openjdk"
Environment="LIBERTY_HOME=/opt/ol"
ExecStart=/opt/ol/bin/server run defaultServer
ExecStop=/opt/ol/bin/server stop defaultServer
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

6. **Enable and start service**:
```bash
sudo systemctl daemon-reload
sudo systemctl enable liberty
sudo systemctl start liberty
sudo systemctl status liberty
```

### Production Configuration

Update `/opt/ol/usr/servers/defaultServer/server.xml`:

```xml
<!-- Increase performance settings for production -->
<threadPool coreSize="50" maxSize="200" keepAliveTime="60s" queueSize="500" />

<!-- Enable HTTPS -->
<httpEndpoint id="defaultHttpEndpoint"
              httpPort="9080"
              httpsPort="9443"
              sslDefault="true" />

<!-- Configure SSL -->
<keyStore id="defaultKeyStore"
          location="/path/to/keystore.jks"
          password="${keystore_password}" />

<ssl id="defaultSSLConfig"
     keyStoreRef="defaultKeyStore"
     trustStoreRef="defaultKeyStore" />

<!-- Enable monitoring -->
<feature>monitoring-1.0</feature>

<!-- Configure access logging -->
<accessLogging
    filePath="${server.output.dir}/logs/http_access.log"
    logFormat="%h %u %t &quot;%r&quot; %s %b %D %{User-Agent}i" />
```

### SSL/TLS Setup

1. **Create self-signed certificate** (for testing):
```bash
keytool -genkey -alias liberty \
  -keyalg RSA -keysize 2048 \
  -keystore /opt/ol/usr/servers/defaultServer/resources/security/key.jks \
  -validity 365 -storepass changeit
```

2. **Use production certificate**:
   - Obtain certificate from trusted CA
   - Import into keystore:
```bash
keytool -import -alias liberty \
  -file /path/to/certificate.cer \
  -keystore /opt/ol/usr/servers/defaultServer/resources/security/key.jks \
  -storepass changeit
```

## Docker Deployment

### Building Docker Image

```bash
# Build the image
docker build -f liberty/Dockerfile -t bank-app/liberty:1.0.0 .

# Tag for registry
docker tag bank-app/liberty:1.0.0 myregistry.azurecr.io/bank-app/liberty:1.0.0

# Push to registry
docker push myregistry.azurecr.io/bank-app/liberty:1.0.0
```

### Running Container

```bash
docker run -d \
  --name liberty-api \
  -p 9080:9080 \
  -p 9443:9443 \
  -e BACKEND_HOST=fastapi-backend \
  -e BACKEND_PORT=8000 \
  -e APP_NAME="Bank Application Migration" \
  -e APP_VERSION="1.0.0" \
  --link fastapi-backend:fastapi-backend \
  bank-app/liberty:1.0.0
```

### Docker Compose Production Setup

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  liberty:
    image: bank-app/liberty:1.0.0
    ports:
      - "9080:9080"
      - "9443:9443"
    depends_on:
      - web
    environment:
      - BACKEND_HOST=web
      - BACKEND_PORT=8000
      - APP_NAME=Bank Application Migration
      - APP_VERSION=1.0.0
      - ENABLE_HTTPS=true
    volumes:
      - liberty_logs:/opt/liberty/usr/servers/defaultServer/logs
      - ./certs:/opt/liberty/usr/servers/defaultServer/resources/security:ro
    networks:
      - bank-network
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9080/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  web:
    image: bank-app/fastapi:1.0.0
    expose:
      - "8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/bank_migration
    depends_on:
      - db
    networks:
      - bank-network
    restart: always

  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: bank_migration
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - bank-network
    restart: always

volumes:
  postgres_data:
  liberty_logs:

networks:
  bank-network:
```

Deploy:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes 1.19+ cluster
- kubectl configured
- Docker image pushed to registry

### Deployment Manifest

Create `liberty-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: liberty-api-gateway
  labels:
    app: liberty-api
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 1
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
        image: myregistry.azurecr.io/bank-app/liberty:1.0.0
        imagePullPolicy: Always
        ports:
        - containerPort: 9080
          name: http
        - containerPort: 9443
          name: https
        env:
        - name: BACKEND_HOST
          value: "fastapi-backend"
        - name: BACKEND_PORT
          value: "8000"
        - name: APP_NAME
          value: "Bank Application Migration"
        - name: APP_VERSION
          value: "1.0.0"
        resources:
          requests:
            cpu: 500m
            memory: 1Gi
          limits:
            cpu: 1000m
            memory: 2Gi
        livenessProbe:
          httpGet:
            path: /health
            port: 9080
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: 9080
          initialDelaySeconds: 20
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 2
        volumeMounts:
        - name: logs
          mountPath: /opt/liberty/usr/servers/defaultServer/logs
      volumes:
      - name: logs
        emptyDir: {}

---
apiVersion: v1
kind: Service
metadata:
  name: liberty-api-service
  labels:
    app: liberty-api
spec:
  type: LoadBalancer
  selector:
    app: liberty-api
  ports:
  - port: 9080
    targetPort: 9080
    protocol: TCP
    name: http
  - port: 9443
    targetPort: 9443
    protocol: TCP
    name: https

---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: liberty-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: liberty-api-gateway
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

Deploy to Kubernetes:
```bash
kubectl apply -f liberty-deployment.yaml
kubectl rollout status deployment/liberty-api-gateway
kubectl get svc liberty-api-service
```

## Monitoring and Maintenance

### Health Check

```bash
curl -v http://localhost:9080/health
```

### View Logs

```bash
# Real-time logs
tail -f /opt/ol/usr/servers/defaultServer/logs/console.log

# Access logs
tail -f /opt/ol/usr/servers/defaultServer/logs/http_access.log

# Using journalctl (systemd)
journalctl -u liberty -f
```

### Monitor Performance

```bash
# CPU and memory usage
docker stats liberty

# Connection statistics
netstat -an | grep 9080 | wc -l

# Detailed metrics (if monitoring-1.0 enabled)
curl http://localhost:9080/metrics
```

### Backup Configuration

```bash
tar -czf liberty-backup-$(date +%Y%m%d).tar.gz \
  /opt/ol/usr/servers/defaultServer/server.xml \
  /opt/ol/usr/servers/defaultServer/bootstrap.properties \
  /opt/ol/usr/servers/defaultServer/jvm.options
```

### Update Liberty

```bash
# Check current version
server version defaultServer

# Download new version
wget https://github.com/OpenLiberty/open-liberty/releases/download/23.0.0.12/openliberty-23.0.0.12.zip

# Install alongside existing (for backup)
unzip -d /opt/ol-23.0.0.12 openliberty-23.0.0.12.zip

# Stop current server
systemctl stop liberty

# Update LIBERTY_HOME and restart
systemctl start liberty
```

## Troubleshooting

### Server Won't Start

1. Check Java installation:
```bash
java -version
```

2. Check LIBERTY_HOME:
```bash
echo $LIBERTY_HOME
```

3. Verify configuration:
```bash
server validate defaultServer
```

4. Check logs:
```bash
tail -100 /opt/ol/usr/servers/defaultServer/logs/console.log
```

### High Memory Usage

1. Increase heap:
```properties
# In jvm.options
-Xmx2048m
```

2. Configure GC:
```properties
-XX:+UseG1GC
-XX:MaxGCPauseMillis=100
```

3. Monitor memory:
```bash
jstat -gc -h10 <pid> 1000
```

### Slow Response Times

1. Check backend API:
```bash
curl -w "@curl-format.txt" http://localhost:8000/health
```

2. Enable request timing:
```xml
<feature>requestTiming-1.0</feature>
```

3. Review access logs for slow requests:
```bash
grep "4[0-9][0-9]" logs/http_access.log
```

## Support and Resources

- [OpenLiberty Documentation](https://openliberty.io/docs/)
- [IBM Support Portal](https://www.ibm.com/support/)
- Project GitHub: [OpenLiberty](https://github.com/OpenLiberty/)
