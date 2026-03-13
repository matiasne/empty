# Bank Application Migration

A production-ready FastAPI application for bank data migration with PostgreSQL database and Docker containerization.

## Features

- FastAPI web framework with automatic API documentation
- PostgreSQL database with SQLAlchemy ORM
- Docker containerization for easy deployment
- Database migrations with Alembic
- Comprehensive logging and error handling
- Code linting and formatting with Black, isort, and flake8
- Environment-based configuration
- Health check endpoints
- **IBM OpenLiberty JVM Server** as API Gateway and reverse proxy
- CORS support for modern UI frameworks (React, Vue.js, Angular)
- Enterprise-grade security and performance

## Tech Stack

- **Python 3.11**
- **FastAPI** - Modern, fast web framework
- **PostgreSQL** - Robust relational database
- **SQLAlchemy** - SQL toolkit and ORM
- **Docker** - Containerization
- **Alembic** - Database migration tool
- **IBM OpenLiberty 23.0** - Enterprise Java application server
- **Jakarta EE 9.0** - Java enterprise platform
- **Maven** - Java build automation

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Application configuration
│   ├── database.py          # Database connection and session
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── api/                 # API routes
│   ├── core/                # Core functionality
│   └── utils/               # Utility functions
├── migrations/              # Alembic migrations
├── tests/                   # Test files
├── docker/                  # Docker configuration files
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # Multi-container setup
└── .env.example            # Environment variables template
```

## Quick Start

### Using Docker (Recommended)

1. Copy environment variables:
   ```bash
   cp .env.example .env
   ```

2. Build and start services:
   ```bash
   docker-compose up --build
   ```

3. Access the application:
   - **Liberty API Gateway**: http://localhost:9080/api/v1/ (Recommended for frontend)
   - Direct FastAPI Backend: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

#### Services Running:
- **Liberty JVM Server** (Port 9080): Enterprise API gateway with CORS support
- **FastAPI Backend** (Port 8000): REST API implementation
- **PostgreSQL** (Port 5432): Database
- **Redis** (Port 6379): Caching layer

### Local Development

1. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. Run database migrations:
   ```bash
   alembic upgrade head
   ```

5. Start the application:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Database Migrations

Create new migration:
```bash
alembic revision --autogenerate -m "Description"
```

Apply migrations:
```bash
alembic upgrade head
```

## Testing

Run tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app tests/
```

## Code Quality

Format code:
```bash
black app tests
isort app tests
```

Lint code:
```bash
flake8 app tests
```

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation
- `GET /redoc` - Alternative API documentation

## Liberty JVM Server Configuration

The project includes IBM OpenLiberty JVM Server for production-grade API hosting:

- **Configuration Files**: See `liberty/` directory
- **Main Configuration**: `liberty/server.xml`
- **JVM Settings**: `liberty/jvm.options`
- **API Proxy**: Reverse proxy servlet for FastAPI backend
- **Documentation**: `liberty/README.md` and `liberty/DEPLOYMENT.md`

### Quick Liberty Setup

```bash
# Build Liberty Docker image and start
docker-compose up --build liberty

# Test Liberty health check
curl http://localhost:9080/health

# Access API through Liberty Gateway
curl http://localhost:9080/api/v1/customers
```

### Frontend Integration (React, Vue, Angular)

Liberty is pre-configured with CORS headers for modern UI frameworks:

```javascript
// React example
fetch('http://localhost:9080/api/v1/customers')
  .then(res => res.json())
  .then(data => console.log(data))
  .catch(err => console.error(err));
```

### Production Deployment

For production deployment instructions, see `liberty/DEPLOYMENT.md`:
- Linux/Windows system installation
- Kubernetes deployment manifests
- SSL/TLS configuration
- Performance tuning
- Monitoring and maintenance

## Environment Variables

See `.env.example` for required environment variables.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React/Vue)                 │
│                  http://localhost:3000                  │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ HTTP/CORS
                         ▼
┌─────────────────────────────────────────────────────────┐
│        Liberty JVM Server (Port 9080)                   │
│  - API Gateway                                          │
│  - CORS Handler                                         │
│  - Reverse Proxy                                        │
│  http://localhost:9080/api/v1                          │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ HTTP
                         ▼
┌─────────────────────────────────────────────────────────┐
│        FastAPI Backend (Port 8000)                      │
│  - REST API Implementation                              │
│  - Business Logic                                       │
│  http://localhost:8000                                 │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ SQL
                         ▼
┌─────────────────────────────────────────────────────────┐
│        PostgreSQL Database (Port 5432)                  │
│  - Customer Data                                        │
│  - Account Information                                  │
│  - Transaction Records                                 │
└─────────────────────────────────────────────────────────┘
```

## License

This project is licensed under the MIT License.