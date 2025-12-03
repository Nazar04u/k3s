"""
FastAPI main application.
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from .celery_app import celery_app
from .tasks import heavy_random_task
from .database import init_databases

app = FastAPI(title="Celery Redis Dual DB App", version="1.0.0")


@app.on_event("startup")
async def startup_event():
    """Initialize databases on startup."""
    init_databases()


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Celery Redis Dual DB App"}


@app.post("/start-task/")
async def start_heavy_task():
    """
    Start the heavy computation task.
    Waits for the task to complete and returns the result.
    """
    task = heavy_random_task.delay()
    # Wait for task to complete (up to 5 minutes)
    result = task.get(timeout=300)
    
    return JSONResponse(
        {
            "task_id": task.id,
            "status": "completed",
            "result": result,
        }
    )


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

