"""Local Ollama calls: embeddings (Task 2) and answers (Task 3, 4)."""
import httpx
import numpy as np
from app.config import settings


def embed(texts: list[str]) -> np.ndarray:
    r = httpx.post(f"{settings.OLLAMA_URL}/api/embed",
                   json={"model": settings.EMBED_MODEL, "input": texts}, timeout=600)
    r.raise_for_status()
    v = np.array(r.json()["embeddings"], dtype="float32")
    return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)


def chat(system: str, user: str) -> str:
    r = httpx.post(f"{settings.OLLAMA_URL}/api/chat", json={
        "model": settings.CHAT_MODEL, "stream": False, "think": False,
        "options": {"temperature": 0},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }, timeout=600)
    r.raise_for_status()
    return r.json()["message"]["content"].strip()
