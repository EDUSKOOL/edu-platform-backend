# EDU Platform Backend

FastAPI backend for authentication, school, student and grade management.

## Tech Stack
- FastAPI
- SQLAlchemy + Alembic
- PostgreSQL (default) / SQLite (dev)
- JWT (python-jose)
- passlib[bcrypt]
- boto3 (S3 uploads)
- WeasyPrint (PDF)
- Pytest

## Getting Started

### Requirements
- Python 3.11+
- PostgreSQL (or use SQLite for local dev)

### Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Environment Variables (.env)
- DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/eduskool
- JWT_SECRET=change_me
- JWT_ALG=HS256
- JWT_EXPIRES=3600
- S3_BUCKET=
- AWS_ACCESS_KEY_ID=
- AWS_SECRET_ACCESS_KEY=
- AWS_REGION=

### Migrations
```bash
alembic upgrade head
```

### Tests
```bash
pytest
```
