"""TASK 1 - Multi-Format Ingestion
Run    : python -m tasks.task1_ingestion
Output : outputs/task1_ingestion_output.txt
Code   : app/services/loader.py, ingestion.py, queue.py, app/utils/hashing.py"""
import shutil
import time

from docx import Document
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services.ingestion import all_chunks, ingest
from app.views.output import Output
from tasks.sample_data import make

out = Output("task1_ingestion_output.txt")
make()
shutil.rmtree(settings.INDEX_DIR, ignore_errors=True)

out("TASK 1 - Multi-Format Ingestion")
r = ingest()
out(f"Run 1: indexed {len(r['indexed'])} files, {r['total_chunks']} chunks")
r = ingest()
out(f"Run 2: {len(r['skipped'])} unchanged -> skipped")

handbook = settings.DOCS_DIR / "employee_handbook.docx"
doc = Document(handbook)
doc.add_heading("Parking", level=1)
doc.add_paragraph("Two-wheeler parking is free in basement 1.")
doc.save(handbook)
r = ingest()
out(f"Run 3 (1 changed): re-indexed {len(r['indexed'])} file -> {r['indexed']}, skipped {len(r['skipped'])}")

chunks = all_chunks()
ocr = next(c for c in chunks if "(OCR)" in c["page_or_section"])
out("\nOCR fallback chunk (scanned page):")
out(f"  {ocr['source']} | {ocr['page_or_section']} | {ocr['text'][:150]}")
out("\nMetadata of one chunk:")
for key in ("source", "page_or_section", "created_date", "last_synced_at", "allowed_roles"):
    out(f"  {key}: {ocr[key]}")

client = TestClient(app)
start = time.time()
task_id = client.post("/ingest").json()["task_id"]
out(f"\nPOST /ingest -> task_id {task_id} (returned in {time.time() - start:.2f}s)")
for _ in range(60):
    state = client.get(f"/ingest/{task_id}").json()
    if state["status"] in ("SUCCESS", "FAILURE"):
        break
    time.sleep(1)
out(f"GET /ingest/{{task_id}} -> {state['status']}")
