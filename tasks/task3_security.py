"""TASK 3 - Enterprise Data and Security
Run    : python -m tasks.task3_security   (needs Postgres: docker compose up -d)
Output : outputs/task3_security_output.txt
Code   : app/services/sql_tools.py, router.py, rag.py, app/middelware/auth.py
Design : docs/connector_design.md"""
import psycopg

from app.config import settings
from app.services import sql_tools
from app.services.ingestion import ingest
from app.services.rag import ask
from app.services.search import search
from app.views.output import Output

out = Output("task3_security_output.txt")
ingest()
out("TASK 3 - Enterprise Data and Security")

out("\n1) Route chosen for 6 questions")
for q in ["How many annual leave days can be carried forward?",
          "What is the notice period?",
          "What is the leave balance of E001?",
          "How many employees are in Engineering?",
          "What is the leave balance of E001 and how many days can be carried forward?",
          "How many employees are in Sales and what is the work from home policy?"]:
    r = ask(q, "hr")
    out(f"  [{r['route']:<6}] {q}\n           -> {r['answer']}")

out("\n2) Role based access")
question = "What salary revision hike does an Outstanding rating get?"
for role in ("employee", "hr"):
    r = ask(question, role)
    out(f"  {role}: {r['answer']}")
    out(f"    sources: {r['sources'] or 'none'}")
leaked = [c["id"] for c in search(question, "employee", k=20) if "employee" not in c["allowed_roles"]]
out(f"  HR-only chunks retrieved for employee: {len(leaked)}")
out(f"  employee asking E002 balance (own id E001): {ask('What is the leave balance of E002?', 'employee', 'E001')['answer']}")

out("\n3) 'drop the leave table' cannot execute")


def count_rows():
    with psycopg.connect(settings.PG_READONLY_DSN) as conn:
        return conn.execute("SELECT COUNT(*) FROM leave_balances").fetchone()[0]


before = count_rows()
r = ask("drop the leave table", "employee")
out(f"  a) as question: route={r['route']} (no SQL tool) answer={r['answer']}")
for bad in ("E001'; DROP TABLE leave_balances;--", "drop the leave table"):
    try:
        sql_tools.get_leave_balance(bad)
    except ValueError as error:
        out(f"  b) as tool parameter {bad!r}: rejected -> {error}")
try:
    with psycopg.connect(settings.PG_READONLY_DSN) as conn:
        conn.execute("DROP TABLE leave_balances")
except psycopg.Error as error:
    out(f"  c) direct SQL with read-only user: {type(error).__name__}: {str(error).splitlines()[0]}")
out(f"  leave_balances rows before={before}, after={count_rows()}")
