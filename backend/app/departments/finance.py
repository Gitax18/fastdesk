import re

from app.departments.base import DepartmentConfig
from app.schemas.tool import ToolCall
from app.schemas.triage import TicketTriage

REFERENCE_ID = re.compile(r"\bRMB-\d{4,}\b", re.IGNORECASE)


def select_tool(text: str, triage: TicketTriage) -> ToolCall | None:
    match = REFERENCE_ID.search(text)
    if not match:
        return None
    reference_id = match.group().upper()
    return ToolCall(name="get_demo_reimbursement_status", args={"reference_id": reference_id})


CONFIG = DepartmentConfig(
    id="finance",
    name="Finance",
    instructions="Explain the process and timelines. Never state an amount or a payment "
    "status unless it appears in the material.",
    select_tool=select_tool,
)
