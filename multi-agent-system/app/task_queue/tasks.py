"""Async tasks for work that shouldn't block the request/response cycle.

FastAPI pushes slower jobs (e.g. multi-step research) here and returns a
task ID immediately; the client polls /status/{task_id}.
"""
import asyncio

from agents.router import run_multi_agent
from task_queue.celery_app import celery_app


@celery_app.task(name="run_research_task", bind=True, max_retries=2)
def run_research_task(self, query: str, history: list[dict]) -> dict:
    try:
        return asyncio.run(run_multi_agent(query, history))
    except Exception as exc:  # noqa: BLE001
        raise self.retry(exc=exc, countdown=2)
