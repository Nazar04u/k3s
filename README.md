# Django Celery Redis Project with Dual Database Support

This project implements a Django application with Celery + Redis for asynchronous task processing, writing results to both PostgreSQL (default) and MonetDB in parallel.

## Features

- **Celery + Redis**: Asynchronous task processing with Redis as broker and result backend
- **Dual Database Support**: Results are written to both PostgreSQL and MonetDB databases simultaneously
- **Heavy Computation Task**: A Celery task that runs 1,000,000 iterations and generates a random integer (1-10,000)
- **Result Model**: Stores task results with value, task_id, and timestamp

## Project Structure

```
k3s_proj/
├── app/
│   ├── models.py          # Result model
│   ├── tasks.py           # Celery task implementation
│   ├── views.py           # API endpoint to start tasks
│   ├── admin.py           # Django admin configuration
│   └── db_router.py       # Database router for dual DB support
├── k3s_proj/
│   ├── settings.py        # Django settings with Celery and DB config
│   ├── celery.py          # Celery app configuration
│   ├── urls.py            # URL routing
│   └── __init__.py        # Celery app initialization
└── manage.py
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file or set environment variables:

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

# Redis (Celery broker and backend)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### 3. Database Setup

Create both databases in PostgreSQL:

```sql
CREATE DATABASE k3s_db;
CREATE DATABASE monet_db;
```

### 4. Run Migrations

Run migrations for both databases:

```bash
# Default database (PostgreSQL)
python manage.py migrate

# MonetDB
python manage.py migrate --database=monet_db
```

### 5. Start Services

**Terminal 1 - Django Development Server:**
```bash
python manage.py runserver
```

**Terminal 2 - Celery Worker:**
```bash
celery -A k3s_proj worker -l info
```

**Terminal 3 - Redis (if not running as service):**
```bash
redis-server
```

## Usage

### Start a Task via API

```bash
curl -X POST http://127.0.0.1:8000/start-task/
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

### Django Admin

Access the admin panel at `http://127.0.0.1:8000/admin/` to view all results stored in the default database.

### Check Results in Both Databases

```python
# In Django shell: python manage.py shell

from app.models import Result

# Results from default PostgreSQL database
Result.objects.using("default").all()

# Results from MonetDB
Result.objects.using("monet_db").all()
```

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
- `task_id`: CharField storing the Celery task ID
- `created_at`: DateTimeField with auto-created timestamp

## Notes

- The task blocks the HTTP request until completion (up to 5 minutes timeout)
- Both database writes happen in separate transactions for data integrity
- The database router allows migrations to both databases
- Results are stored identically in both databases for redundancy

