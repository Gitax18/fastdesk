import re
from typing import Literal

from app.schemas.triage import Department, TicketTriage

Route = Department | Literal["clarify", "escalate"]

MIN_CONFIDENCE = 0.6
SENSITIVE = re.compile(
    r"\b(breach|phish|hack(ed|er|ing)|malware|ransomware|virus|stolen|harass|threat|data leak)",
    re.IGNORECASE,
)


def decide_route(triage: TicketTriage, text: str) -> Route:
    """Safety comes first: a sensitive ticket always goes to a human."""
    if SENSITIVE.search(text):
        return "escalate"
    if triage.needs_clarification or triage.confidence < MIN_CONFIDENCE:
        return "clarify"
    return triage.department
