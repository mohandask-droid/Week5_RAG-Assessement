"""Task 3 - role from request header. Demo only: a real app takes the role from a verified login token."""
from fastapi import Header, HTTPException


def current_user(x_role: str = Header(default="employee"), x_emp_id: str | None = Header(default=None)):
    if x_role not in ("employee", "hr"):
        raise HTTPException(403, "Unknown role")
    return {"role": x_role, "emp_id": x_emp_id}
