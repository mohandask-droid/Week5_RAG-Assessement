"""Task 2 - BM25, vector, hybrid (RRF) and cross-encoder reranker over the same chunks.
The role filter runs BEFORE ranking, so blocked chunks never enter any result (Task 3)."""
import re
from functools import lru_cache

import numpy as np
from rank_bm25 import BM25Okapi

from app.config import settings
from app.services.ingestion import all_chunks
from app.utils.llm import embed

RRF_K = 60
MODES = ("bm25", "vector", "hybrid", "rerank")


def tokenize(text):
    return re.findall(r"[a-z]+-\d+|[a-z0-9]+", text.lower())   # keeps 'hr-204' as one token


@lru_cache(maxsize=1)
def _reranker():
    from sentence_transformers import CrossEncoder
    return CrossEncoder(settings.RERANK_MODEL)


def _bm25(query, chunks, k):
    scores = BM25Okapi([tokenize(c["text"]) for c in chunks]).get_scores(tokenize(query))
    return [chunks[i] for i in np.argsort(-scores, kind="stable")[:k]]


def _vector(query, chunks, k):
    scores = np.array([c["vector"] for c in chunks]) @ embed([query])[0]
    return [chunks[i] for i in np.argsort(-scores, kind="stable")[:k]]


def hybrid_search(query, chunks, k):
    scores, by_id = {}, {}
    for ranking in (_bm25(query, chunks, 20), _vector(query, chunks, 20)):
        for rank, chunk in enumerate(ranking, 1):
            scores[chunk["id"]] = scores.get(chunk["id"], 0) + 1 / (RRF_K + rank)
            by_id[chunk["id"]] = chunk
    return [by_id[i] for i in sorted(scores, key=scores.get, reverse=True)[:k]]


def search(query, role, mode="rerank", k=5, chunk_size=settings.CHUNK_SIZE):
    chunks = [c for c in all_chunks(chunk_size) if role in c["allowed_roles"]]
    if not chunks:
        return []
    if mode == "bm25":
        return _bm25(query, chunks, k)
    if mode == "vector":
        return _vector(query, chunks, k)
    if mode == "hybrid":
        return hybrid_search(query, chunks, k)
    top20 = hybrid_search(query, chunks, 20)
    scores = _reranker().predict([(query, c["text"]) for c in top20])
    return [top20[i] for i in np.argsort(-np.array(scores), kind="stable")[:k]]
