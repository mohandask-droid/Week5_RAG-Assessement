"""TASK 2 - Hybrid Search and Reranking
Run    : python -m tasks.task2_search   (run task1 first)
Output : outputs/task2_search_output.txt
Code   : app/services/search.py"""
import json

from app.config import settings
from app.services.ingestion import ingest
from app.services.search import MODES, search
from app.views.output import Output

out = Output("task2_search_output.txt")
ingest()
questions = json.loads((settings.BASE / "data" / "search_questions.json").read_text(encoding="utf-8"))
NAMES = {"bm25": "BM25", "vector": "Vector", "hybrid": "Hybrid", "rerank": "Hybrid + rerank"}
hits = dict.fromkeys(MODES, 0)

out("TASK 2 - Hybrid Search and Reranking (hit = correct chunk in top 3)")
out(f"{'#':<3}{'BM25':<6}{'Vec':<6}{'Hyb':<6}{'Rerank':<8}Question")
for number, item in enumerate(questions, 1):
    row = []
    for mode in MODES:
        top3 = search(item["q"], "hr", mode, k=3)          # rerank = hybrid top 20 -> keep best 3 (of 5)
        ok = any(c["source"] == item["source"] and item["evidence"].lower() in c["text"].lower() for c in top3)
        hits[mode] += ok
        row.append("Y" if ok else "-")
    out(f"{number:<3}{row[0]:<6}{row[1]:<6}{row[2]:<6}{row[3]:<8}{item['q']}")

out("\nHit rate @3: " + " | ".join(f"{NAMES[m]} {hits[m]}/{len(questions)}" for m in MODES))
