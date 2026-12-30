import re

from app.departments.base import DepartmentConfig
from app.schemas.tool import ToolCall
from app.schemas.triage import TicketTriage

REPAIR_CATEGORIES = {"maintenance", "electricity", "cleaning", "air_conditioning"}
PROBLEM = re.compile(r"\b(broken|leak\w*|repair|not working)\b", re.IGNORECASE)
LOCATION = re.compile(
    r"\b(?:(?:(?:meeting|conference) )?room|floor) (?=\w*\d)[\w-]+", re.IGNORECASE
)


def select_tool(text: str, triage: TicketTriage) -> ToolCall | None:
    if triage.category not in REPAIR_CATEGORIES and not PROBLEM.search(text):
        return None
    match = LOCATION.search(text)
    location = match.group()[:100] if match else "unspecified"
    issue = text.splitlines()[0]  # the ticket title
    return ToolCall(
        name="create_demo_maintenance_request", args={"location": location, "issue": issue}
    )


CONFIG = DepartmentConfig(
    id="facilities",
    name="Facilities",
    instructions="Say what the employee can check or do now, and which details to add. "
    "Never promise a repair or a follow-up.",
    select_tool=select_tool,
)
