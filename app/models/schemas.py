"""Request models (API)."""
from pydantic import BaseModel


class AskRequest(BaseModel):
    question: str
