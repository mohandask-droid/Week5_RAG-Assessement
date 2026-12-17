"""Task 3 - route a question: policy -> RAG, data -> SQL, mixed -> both. Rule based, so it is predictable."""
import re

DEPARTMENTS = ["Engineering", "HR", "Finance", "Sales"]
POLICY_WORDS = r"policy|rule|allowed|carry|notice|salary|revision|holiday|carry|carried|work from home|probation|how do|can i|what is"


def find_emp_id(q):
    match = re.search(r"\bE\d{3}\b", q, re.I)
    return match.group(0).upper() if match else None


def find_department(q):
    for d in DEPARTMENTS:
        if re.search(rf"\b{d}\b", q, re.I):
            return d
    return None


def wants_data(q):
    balance = bool(find_emp_id(q)) and bool(re.search(r"balance|leaves? (left|remaining)", q, re.I))
    count = bool(re.search(r"how many (employees|people)|employee count|headcount", q, re.I))
    return balance or (count and bool(find_department(q)))


def route(q: str) -> str:
    if wants_data(q):
        # 'mixed' = data plus a second part asking about policy
        return "mixed" if re.search(r"\band\b.*(" + POLICY_WORDS + ")", q, re.I) else "data"
    return "policy"
