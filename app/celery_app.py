"""
Celery application configuration.
"""

import os
import platform
from celery import Celery

# Celery configuration
# For Docker: use service name (e.g., "redis") or host.docker.internal for Windows
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")
REDIS_DB = os.getenv("REDIS_DB", "0")

# If running in Docker on Windows, use host.docker.internal
if os.getenv("DOCKER_ENV") == "true" and platform.system() == "Windows":
    REDIS_HOST = "host.docker.internal"

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}")

# Create Celery app
celery_app = Celery(
    "app",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["app.tasks"],
)

# Determine pool type based on platform
# Windows and Docker: use 'solo' pool (single process, no forking)
# Linux: can use 'prefork' for better performance
if platform.system() == "Windows" or os.getenv("CELERY_POOL") == "solo":
    pool_type = "solo"
else:
    pool_type = os.getenv("CELERY_POOL", "prefork")

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=300,
    worker_pool=pool_type,  # Use solo for Windows/Docker compatibility
    broker_connection_retry_on_startup=True,
    broker_connection_retry=True,
    broker_connection_max_retries=10,
)

