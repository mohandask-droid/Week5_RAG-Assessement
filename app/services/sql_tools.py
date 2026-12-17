"""Task 3 - safe SQL tools: fixed templates, validated parameters, read-only DB user.
No user or LLM text is ever turned into SQL."""
import re
import psycopg

from app.config import settings

LEAVE_SQL = """SELECT e.emp_id, e.name, l.annual_left, l.sick_left
               FROM employees e JOIN leave_balances l USING (emp_id) WHERE e.emp_id = %s"""
COUNT_SQL = "SELECT COUNT(*) FROM employees WHERE lower(department) = lower(%s)"


def _query(sql, params):
    with psycopg.connect(settings.PG_READONLY_DSN, connect_timeout=5) as conn:
        conn.read_only = True
        return conn.execute(sql, params).fetchone()


def get_leave_balance(emp_id: str):
    if not re.fullmatch(r"E\d{3}", emp_id):
        raise ValueError("Invalid emp_id (expected like E001)")
    row = _query(LEAVE_SQL, (emp_id,))
    return dict(zip(("emp_id", "name", "annual_left", "sick_left"), row)) if row else None


def count_employees(department: str) -> int:
    if not re.fullmatch(r"[A-Za-z ]{2,30}", department):
        raise ValueError("Invalid department name")
    return _query(COUNT_SQL, (department,))[0]
