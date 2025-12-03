"""
Celery tasks for heavy computation.
"""

import random
from celery import shared_task
from .models import Result
from .database import get_postgres_session, monet_engine, monet_conn


@shared_task(bind=True)
def heavy_random_task(self):
    """
    Heavy computation task that:
    1. Runs 100,000,000 iterations
    2. Generates a random integer between 1 and 10,000
    3. Saves the result to both Postgres (default) and MonetDB in parallel
    """
    # Heavy loop: 100,000,000 iterations
    for _ in range(1_000_000_000):
        pass

    value = random.randint(1, 10_000)
    task_id = self.request.id
    res_id = 0
    print("Task ID: ", task_id)

    # Write to both databases in parallel
    with get_postgres_session() as postgres_session:
        result_postgres = Result(value=value, task_id=task_id)
        postgres_session.add(result_postgres)
        postgres_session.flush()  # Flush to get ID without committing
        result_id_postgres = result_postgres.id
        res_id = result_id_postgres
        print("Task ID: ", task_id)
        print("Result ID: ", result_id_postgres)
        print("Value: ", value)
        # Context manager will commit automatically

    result_monet = Result(value=value, task_id=task_id)
    monet_engine.execute("INSERT INTO results (value, id, task_id) VALUES (%s, %s, %s)", (value, res_id, task_id))
    monet_conn.commit()
    result_id_monet = monet_engine.lastrowid
    monet_engine.close()
    return {
        "task_id": task_id,
        "value": value,
        "result_id_postgres": result_id_postgres,
        "result_id_monet": result_id_monet,
        "status": "completed",
    }
