"""Task 4 - experiment log and one-page client summary, built from the real scores."""
import math
from datetime import date

from app.config import settings
from app.services.evaluation import METRICS


def _fmt(v):
    return "n/a" if math.isnan(v) else f"{v:.2f}"


def experiment_log(configs, decision, failures, fix):
    lines = ["# Experiment log", "", f"Date: {date.today()}", "",
             "| Config | What changed | " + " | ".join(METRICS) + " | Unanswerable refused |",
             "|---" * (len(METRICS) + 3) + "|"]
    for c in configs:
        lines.append(f"| {c['name']} | {c['change']} | " + " | ".join(_fmt(c["avg"][m]) for m in METRICS)
                     + f" | {c['refused']} |")
    lines += ["", f"**Decision:** {decision}", "", "## 3 worst questions", "",
              "| Question | Failure type | Scores |", "|---|---|---|"]
    for f in failures:
        lines.append(f"| {f['question']} | {f['type']} | " + ", ".join(f"{m}={_fmt(f['scores'][m])}" for m in METRICS) + " |")
    lines += ["", "## Fix applied to the worst one", "", fix]
    (settings.OUTPUT_DIR / "task4_experiment_log.md").write_text("\n".join(lines), encoding="utf-8")


def client_summary(best):
    faith, precision = best["avg"]["faithfulness"], best["avg"]["context_precision"]

    def per_ten(v):
        return "not measured" if math.isnan(v) else f"about {round(v * 10)} out of 10"

    text = f"""# Enterprise Search Assistant - Client Summary

## What it does
One place to ask questions across leave and salary policies, the employee handbook, leave data
and the HR database. Each person sees only what their role allows.

## How trustworthy are the answers?
**Faithfulness: {_fmt(faith)}.** Of the statements the assistant makes, {per_ten(faith)} are backed by company documents.
The rest must be checked before anyone acts on them.

**Retrieval precision: {_fmt(precision)}.** This measures whether the useful passages are ranked above unrelated ones
({per_ten(precision)}, weighted by rank). A higher value means less noise reaches the answer.

**Questions with no answer in the documents:** correctly refused {best['refused']}.

## Recommended setup
{best['name']} ({best['change']}).

## Limits of this result
Tested on 15 questions over 4 sample documents, scored by a small local model. Treat it as an early
indication, not a guarantee. Next step: repeat on real documents with a larger question set.

## Security
HR-only documents are filtered out before search for employees. The database account can only read.
The role is currently taken from a request header, so real login must be added before production.
"""
    (settings.OUTPUT_DIR / "task4_client_summary.md").write_text(text, encoding="utf-8")
