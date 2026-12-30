import re

from app.departments.base import DepartmentConfig
from app.schemas.tool import ToolCall
from app.schemas.triage import TicketTriage

EMPLOYEE_ID = re.compile(r"\bEMP-\d{4}\b", re.IGNORECASE)


def select_tool(text: str, triage: TicketTriage) -> ToolCall | None:
    match = EMPLOYEE_ID.search(text)
    if not match:
        return None
    return ToolCall(name="get_demo_leave_balance", args={"employee_id": match.group().upper()})


CONFIG = DepartmentConfig(
    id="hr",
    name="Human Resources",
    instructions="Explain the relevant policy clearly and kindly. Never guess personal data.",
    select_tool=select_tool,
)
