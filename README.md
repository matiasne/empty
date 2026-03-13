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

## Tech Stack

- **Python 3.11**
- **FastAPI** - Modern, fast web framework
- **PostgreSQL** - Robust relational database
- **SQLAlchemy** - SQL toolkit and ORM
- **Docker** - Containerization
- **Alembic** - Database migration tool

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
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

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

## Environment Variables

See `.env.example` for required environment variables.

## License

This project is licensed under the MIT License.