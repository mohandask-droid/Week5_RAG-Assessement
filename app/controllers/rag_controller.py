"""Connects API requests to services."""
from app.services import queue, rag


def start_ingest():
    return {"task_id": queue.submit()}


def ingest_status(task_id):
    return queue.status(task_id)


def ask(question, user):
    result = rag.ask(question, user["role"], user["emp_id"])
    return result
