from typing import Literal

from pydantic import BaseModel, Field

Department = Literal["it", "hr", "finance", "facilities"]
Priority = Literal["low", "medium", "high"]
TriageSource = Literal["jev", "fallback"]

CATEGORIES: dict[Department, list[str]] = {
    "it": ["vpn_network", "email", "account_password", "hardware", "software", "printer"],
    "hr": ["leave", "attendance", "payslip", "benefits", "policy"],
    "finance": ["reimbursement", "expense", "invoice", "salary"],
    "facilities": ["maintenance", "electricity", "cleaning", "air_conditioning", "room_booking"],
}


class TicketTriage(BaseModel):
    department: Department
    category: str
    priority: Priority
    confidence: float = Field(ge=0.0, le=1.0)
    needs_clarification: bool = False
    clarification_question: str | None = None
    reasoning_summary: str
