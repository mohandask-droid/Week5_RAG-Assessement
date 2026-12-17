"""TASK 4 - Evaluation and Client Report
Run    : python -m tasks.task4_evaluation            (full, slow on CPU)
         python -m tasks.task4_evaluation --limit 3  (quick check first; its reports are NOT for submission)
Output : outputs/task4_evaluation_output.txt, task4_experiment_log.md, task4_client_summary.md
Code   : app/services/evaluation.py, app/views/reports.py"""
import argparse
import json
import math

from app.config import settings
from app.services.evaluation import METRICS, mean, score
from app.services.ingestion import ingest
from app.services.rag import STRICT, rag_answer
from app.views.output import Output
from app.views.reports import client_summary, experiment_log

parser = argparse.ArgumentParser()
parser.add_argument("--limit", type=int, help="only first N answerable questions")
args = parser.parse_args()

out = Output("task4_evaluation_output.txt")
ingest()
golden = [json.loads(x) for x in (settings.BASE / "data" / "golden.jsonl").read_text(encoding="utf-8").splitlines()]
answerable = [g for g in golden if g["source"] != "none"][: args.limit]
unanswerable = [g for g in golden if g["source"] == "none"]

CONFIGS = [{"name": "Config A", "change": "hybrid search, no reranker", "mode": "hybrid"},
           {"name": "Config B", "change": "hybrid search + cross-encoder reranker", "mode": "rerank"}]


def to_row(item, mode, k=5, system=None):
    extra = {"system": system} if system else {}
    r = rag_answer(item["question"], "hr", mode, k, **extra)
    return {"user_input": item["question"], "response": r["answer"],
            "retrieved_contexts": r["contexts"], "reference": item["ground_truth"]}


out("TASK 4 - RAGAS evaluation" + (f" (quick run: {args.limit} questions)" if args.limit else ""))
for c in CONFIGS:
    rows = [to_row(g, c["mode"]) for g in answerable]
    c["rows"], c["scores"] = rows, score(rows)
    c["avg"] = {m: mean([s[m] for s in c["scores"]]) for m in METRICS}
    refused = sum("don't know" in rag_answer(g["question"], "hr", c["mode"])["answer"].lower() for g in unanswerable)
    c["refused"] = f"{refused}/{len(unanswerable)}"
    out(f"{c['name']}: " + ", ".join(f"{m} {c['avg'][m]:.2f}" for m in METRICS) + f", refused {c['refused']}")


def quality(c):
    return mean(list(c["avg"].values()))


failed = sum(math.isnan(v) for c in CONFIGS for s in c["scores"] for v in s.values())
if failed:
    out(f"WARNING: {failed} scores failed (judge timeout or bad JSON). Averages use only the rest.")
if any(math.isnan(v) for c in CONFIGS for v in c["avg"].values()):
    raise SystemExit("A metric has no score at all. Check that Ollama is running, then run again. No report written.")


best = max(CONFIGS, key=quality)
decision = f"Keep {best['name']} ({best['change']}): mean of the 4 metrics {quality(best):.2f}."


def classify(s):
    if any(math.isnan(v) for v in s.values()):
        return "not scored (judge failed)"
    if min(s["context_recall"], s["context_precision"]) < 0.7:
        return "retrieval"
    if min(s["faithfulness"], s["answer_relevancy"]) < 0.7:
        return "generation"
    return "no clear failure"


order = sorted(range(len(answerable)), key=lambda i: mean(list(best["scores"][i].values())))[:3]
failures = [{"question": answerable[i]["question"], "scores": best["scores"][i],
             "type": classify(best["scores"][i])} for i in order]
out("\n3 worst questions:")
for f in failures:
    out(f"  [{f['type']}] {f['question']}")

i, worst = order[0], failures[0]
if worst["type"] == "retrieval":
    change, row = "retrieve 3 chunks instead of 5", to_row(answerable[i], best["mode"], k=3)
else:
    change, row = "stricter answer prompt", to_row(answerable[i], best["mode"], system=STRICT)
after = score([row])[0]
improved = mean(list(after.values())) > mean(list(worst["scores"].values()))
fix = (f"Question: {worst['question']}\n\nChange: {change}\n\n"
       + "\n".join(f"- {m}: {worst['scores'][m]:.2f} -> {after[m]:.2f}" for m in METRICS)
       + f"\n\nResult: {'improved' if improved else 'did not improve'}")
out("\nFix on worst question:\n" + fix)

experiment_log(CONFIGS, decision, failures, fix)
client_summary(best)
out("\nDecision: " + decision)
out("Saved: outputs/task4_experiment_log.md, outputs/task4_client_summary.md")
