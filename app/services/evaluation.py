"""Task 4 - RAGAS with a local Ollama judge."""
import json
import math
import os

os.environ.setdefault("RAGAS_DO_NOT_TRACK", "true")

import httpx
from langchain_core.outputs import Generation, LLMResult
from langchain_ollama import OllamaEmbeddings
from ragas import EvaluationDataset, evaluate
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.llms import BaseRagasLLM
from ragas.metrics import Faithfulness, LLMContextPrecisionWithReference, LLMContextRecall, ResponseRelevancy
from ragas.run_config import RunConfig

from app.config import settings

METRICS = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]


def _schema_from(prompt: str):
    """RAGAS writes the expected JSON schema inside its prompt. Take it out and inline the $refs."""
    start = prompt.find("{", prompt.find("JSON Schema:"))
    if "JSON Schema:" not in prompt or start < 0:
        return "json"
    schema = json.JSONDecoder().raw_decode(prompt[start:])[0]
    defs = schema.pop("$defs", {})

    def inline(node):
        if isinstance(node, dict):
            if "$ref" in node:
                return inline(defs[node["$ref"].split("/")[-1]])
            return {k: inline(v) for k, v in node.items()}
        return [inline(v) for v in node] if isinstance(node, list) else node

    return inline(schema)


class OllamaJudge(BaseRagasLLM):
    """Judge LLM for RAGAS. Ollama is forced to reply in the schema RAGAS asks for,
    because small local models often return broken JSON otherwise."""

    def generate_text(self, prompt, n=1, temperature=0, stop=None, callbacks=None):
        text = prompt.to_string()
        r = httpx.post(f"{settings.OLLAMA_URL}/api/chat", json={
            "model": settings.CHAT_MODEL, "stream": False, "format": _schema_from(text),
            "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 1024},
            "messages": [{"role": "user", "content": text}],
        }, timeout=900)
        r.raise_for_status()
        reply = r.json()["message"]["content"]
        return LLMResult(generations=[[Generation(text=reply) for _ in range(n)]])

    async def agenerate_text(self, prompt, n=1, temperature=0, stop=None, callbacks=None):
        return self.generate_text(prompt, n)


def score(rows: list[dict]) -> list[dict]:
    """rows: user_input, response, retrieved_contexts, reference -> one score dict per row."""
    judge = OllamaJudge(run_config=RunConfig(timeout=900, max_workers=1))
    embeddings = LangchainEmbeddingsWrapper(OllamaEmbeddings(model=settings.EMBED_MODEL, base_url=settings.OLLAMA_URL))
    metrics = [Faithfulness(), ResponseRelevancy(strictness=1),
               LLMContextPrecisionWithReference(name="context_precision"), LLMContextRecall()]
    result = evaluate(EvaluationDataset.from_list(rows), metrics=metrics, llm=judge, embeddings=embeddings,
                      run_config=RunConfig(timeout=900, max_workers=1))
    return [{m: float(row.get(m, math.nan)) for m in METRICS} for row in result.scores]


def mean(values):
    values = [v for v in values if not math.isnan(v)]
    return sum(values) / len(values) if values else math.nan