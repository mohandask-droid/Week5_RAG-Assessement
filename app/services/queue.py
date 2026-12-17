"""Task 1 - POST /ingest returns a task id immediately.
QUEUE_BACKEND=simple (one background thread) or celery (Celery + Redis)."""
import uuid
from concurrent.futures import ThreadPoolExecutor

from app.config import settings
from app.services.ingestion import ingest

_pool = ThreadPoolExecutor(max_workers=1)      # 1 worker = no two writes at once
_tasks = {}

celery_app = None
if settings.QUEUE_BACKEND == "celery":
    from celery import Celery
    celery_app = Celery("rag", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

    @celery_app.task(name="rag.ingest")
    def celery_ingest():
        return ingest()


def submit() -> str:
    if celery_app:
        return celery_ingest.delay().id
    task_id = str(uuid.uuid4())
    _tasks[task_id] = _pool.submit(ingest)
    return task_id


def status(task_id: str) -> dict:
    if celery_app:
        result = celery_app.AsyncResult(task_id)
        return {"status": result.status, "result": result.result if result.successful() else None}
    future = _tasks.get(task_id)
    if not future:
        return {"status": "UNKNOWN", "result": None}
    if not future.done():
        return {"status": "PENDING", "result": None}
    if future.exception():
        return {"status": "FAILURE", "result": str(future.exception())}
    return {"status": "SUCCESS", "result": future.result()}
