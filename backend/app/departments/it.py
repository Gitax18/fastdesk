import re

from app.departments.base import DepartmentConfig
from app.schemas.tool import ToolCall
from app.schemas.triage import TicketTriage

SERVICE = re.compile(r"\b(vpn|email|wi-?fi|sso|printer)s?\b", re.IGNORECASE)


def select_tool(text: str, triage: TicketTriage) -> ToolCall | None:
    match = SERVICE.search(text)
    if not match:
        return None
    service = match.group(1).lower().replace("-", "")
    return ToolCall(name="check_demo_service_status", args={"service": service})


CONFIG = DepartmentConfig(
    id="it",
    name="IT Support",
    instructions="Focus on practical troubleshooting steps the employee can try, in order.",
    select_tool=select_tool,
)
