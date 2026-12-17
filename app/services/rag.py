"""Task 3 - answer with route + role. Task 4 reuses this for evaluation."""
from app.config import settings
from app.services import router, sql_tools
from app.services.search import search
from app.utils.llm import chat

SYSTEM = ("Answer ONLY from the context. If the context does not contain the answer, "
          "reply exactly: I don't know. Keep it to 1-2 sentences.")
STRICT = SYSTEM + " Copy numbers, codes and dates exactly. Do not add anything not written in the context."


def rag_answer(question, role, mode="rerank", k=5, chunk_size=settings.CHUNK_SIZE, system=SYSTEM):
    hits = search(question, role, mode, k, chunk_size)
    context = "\n\n".join(f"[{h['source']} | {h['page_or_section']}] {h['text']}" for h in hits)
    answer = chat(system, f"Context:\n{context}\n\nQuestion: {question}") if hits else "I don't know"
    refused = "don't know" in answer.lower()
    sources = [] if refused else sorted({f"{h['source']} ({h['page_or_section']})" for h in hits[:3]})
    return {"answer": answer, "sources": sources, "contexts": [h["text"] for h in hits]}


def sql_answer(question, role, user_emp_id=None):
    emp_id = router.find_emp_id(question)
    if emp_id:
        if role != "hr" and emp_id != user_emp_id:       # employee sees only own record
            return "Access denied: you can only see your own leave balance."
        row = sql_tools.get_leave_balance(emp_id)
        if not row:
            return f"No employee {emp_id}."
        return f"{row['name']} ({emp_id}) has {row['annual_left']} annual and {row['sick_left']} sick leaves left."
    department = router.find_department(question)
    return f"{department} has {sql_tools.count_employees(department)} employees."


def ask(question, role, user_emp_id=None):
    chosen = router.route(question)
    out = {"route": chosen, "answer": "", "sources": []}
    parts = []
    if chosen in ("data", "mixed"):
        parts.append(sql_answer(question, role, user_emp_id))
        out["sources"].append("HR database")
    if chosen in ("policy", "mixed"):
        policy_q = question
        if chosen == "mixed":
            policy_q = question.split(" and ", 1)[-1]
        result = rag_answer(policy_q, role)
        parts.append(result["answer"])
        out["sources"] += result["sources"]
    out["answer"] = " ".join(parts)
    return out
