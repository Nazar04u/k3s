# FastAPI Celery Redis App with Dual Database Support

Complete FastAPI application with Celery + Redis for asynchronous task processing, writing results to both PostgreSQL and MonetDB in parallel.

## App Structure

```
app/
├── __init__.py          # Package initialization
├── main.py              # FastAPI application
├── celery_app.py        # Celery configuration
├── tasks.py             # Celery tasks
├── models.py            # SQLAlchemy models
├── database.py          # Database configuration and sessions
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Features

- **FastAPI**: Modern async web framework
- **Celery + Redis**: Asynchronous task processing
- **Dual Database**: Writes to PostgreSQL and MonetDB simultaneously
- **Heavy Task**: 1,000,000 iterations + random integer (1-10,000)
- **SQLAlchemy**: ORM for database operations

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Set environment variables or create `.env`:

```env
# PostgreSQL (default database)
POSTGRES_DB=k3s_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# MonetDB (secondary database)
MONET_DB_NAME=monet_db
MONET_DB_USER=postgres
MONET_DB_PASSWORD=postgres
MONET_DB_HOST=localhost
MONET_DB_PORT=5432

# Redis (Celery)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### 3. Database Setup

Create both databases:

```sql
CREATE DATABASE k3s_db;
CREATE DATABASE monet_db;
```

### 4. Start Services

**Terminal 1 - FastAPI Server:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Celery Worker:**
```bash
# Test Redis connection first (recommended)
python test_redis.py

# Then start Celery worker
celery -A app.celery_app worker --loglevel=info --pool=solo
```

**Or use the helper script:**
- Windows: `start_celery.bat`
- Linux/Mac: `chmod +x start_celery.sh && ./start_celery.sh`

**Terminal 3 - Redis (if not running as service):**
```bash
redis-server
```

## Usage

### Start Task via API

```bash
curl -X POST http://127.0.0.0:8000/start-task/
```

Response:
```json
{
  "task_id": "abc123...",
  "status": "completed",
  "result": {
    "task_id": "abc123...",
    "value": 5423,
    "result_id_postgres": 1,
    "result_id_monet": 1,
    "status": "completed"
  }
}
```

### Health Check

```bash
curl http://127.0.0.1:8000/health
```

### API Documentation

FastAPI automatically generates interactive API docs:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Task Details

The `heavy_random_task` Celery task:
1. Runs 1,000,000 iterations (simulating heavy computation)
2. Generates a random integer between 1 and 10,000
3. Saves the result to both PostgreSQL and MonetDB databases in parallel
4. Returns task metadata including IDs from both databases

## Database Schema

The `Result` model has the following fields:
- `id`: Auto-incrementing primary key
- `value`: Integer field storing the random value (1-10,000)
- `task_id`: String field storing the Celery task ID
- `created_at`: DateTime field with auto-created timestamp

## Troubleshooting Redis Connection

If you get Redis connection errors:

1. **Test Redis connection:**
   ```bash
   python test_redis.py
   ```

2. **Check Redis is running:**
   ```bash
   # Local Redis
   redis-cli ping
   # Should return: PONG
   
   # Docker Redis
   docker ps | grep redis
   ```

3. **Set correct Redis host:**
   - Local: `REDIS_HOST=localhost` (default)
   - Docker: `REDIS_HOST=redis` (use service name)
   - Windows Docker: `REDIS_HOST=host.docker.internal`

4. **Or set full Redis URL:**
   ```bash
   set CELERY_BROKER_URL=redis://localhost:6379/0
   set CELERY_RESULT_BACKEND=redis://localhost:6379/0
   ```

5. **Start Redis if not running:**
   ```bash
   # Local
   redis-server
   
   # Docker
   docker run -d -p 6379:6379 --name redis redis:7-alpine
   ```

## Notes

- The task blocks the HTTP request until completion (up to 5 minutes timeout)
- Both database writes happen in separate transactions for data integrity
- Results are stored identically in both databases for redundancy
- Tables are automatically created on application startup
- **Windows**: Use `--pool=solo` to avoid multiprocessing issues
- **Redis**: Connection is tested on startup if `TEST_REDIS_ON_START=true`
