"""API endpoints."""
from fastapi import APIRouter, Depends

from app.controllers import rag_controller
from app.middelware.auth import current_user
from app.models.schemas import AskRequest

router = APIRouter()


@router.post("/ingest", status_code=202)
def ingest(user=Depends(current_user)):
    return rag_controller.start_ingest()


@router.get("/ingest/{task_id}")
def ingest_status(task_id: str):
    return rag_controller.ingest_status(task_id)


@router.post("/ask")
def ask(body: AskRequest, user=Depends(current_user)):
    return rag_controller.ask(body.question, user)
