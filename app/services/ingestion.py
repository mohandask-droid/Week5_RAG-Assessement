"""Task 1 - hashing, metadata, chunk store. Task 2 - vectors stored next to chunks."""
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from app.config import settings
from app.services.loader import LOADERS, load_document
from app.utils.hashing import file_hash
from app.utils.llm import embed
from app.utils.text import chunk_text


def _store_path(chunk_size):
    return Path(settings.INDEX_DIR) / f"store_{chunk_size}.json"


def load_store(chunk_size=settings.CHUNK_SIZE) -> dict:
    path = _store_path(chunk_size)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"files": {}}


def all_chunks(chunk_size=settings.CHUNK_SIZE) -> list[dict]:
    store = load_store(chunk_size)
    return [c for name in sorted(store["files"]) for c in store["files"][name]["chunks"]]


def _roles_for(source, where):
    sheet_key = f"{source}:{where.split()[1]}" if where.startswith("sheet ") else None
    return settings.ACCESS_RULES.get(sheet_key) or settings.ACCESS_RULES.get(source, settings.DEFAULT_ROLES)


def _build_chunks(path, chunk_size):
    created = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")
    synced = datetime.now(timezone.utc).isoformat(timespec="seconds")
    chunks = []
    for item in load_document(path):
        for n, piece in enumerate(chunk_text(item["text"], chunk_size, settings.CHUNK_OVERLAP)):
            chunks.append({
                "id": f"{path.name}|{item['page_or_section']}|{n}",
                "text": piece,
                "source": path.name,
                "page_or_section": item["page_or_section"],
                "created_date": created,
                "last_synced_at": synced,
                "allowed_roles": _roles_for(path.name, item["page_or_section"]),
            })
    for chunk, vector in zip(chunks, embed([c["text"] for c in chunks]) if chunks else []):
        chunk["vector"] = np.round(vector, 6).tolist()
    return chunks


def ingest(folder=None, chunk_size=settings.CHUNK_SIZE) -> dict:
    folder = Path(folder or settings.DOCS_DIR)
    store = load_store(chunk_size)
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in LOADERS and not p.name.startswith("~"))
    indexed, skipped = [], []
    for path in files:
        digest = file_hash(path)
        if store["files"].get(path.name, {}).get("hash") == digest:
            skipped.append(path.name)
            continue
        store["files"][path.name] = {"hash": digest, "chunks": _build_chunks(path, chunk_size)}
        indexed.append(path.name)
    removed = [n for n in store["files"] if n not in {p.name for p in files}]
    for name in removed:                                   # deleted files must not stay searchable
        del store["files"][name]
    path = _store_path(chunk_size)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(store), encoding="utf-8")
    total = sum(len(f["chunks"]) for f in store["files"].values())
    return {"indexed": indexed, "skipped": skipped, "removed": removed, "total_chunks": total}
