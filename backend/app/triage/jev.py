"""Triage with Jev, TypeSafe's decision model. API: https://docs.typesafe.ai/api/system-one"""

import httpx
from langsmith import traceable

from app.config import settings
from app.schemas.triage import CATEGORIES, TicketTriage

DEPARTMENTS = {
    "it": "Laptops, software, passwords, accounts, VPN, email, Wi-Fi, printers",
    "hr": "Leave, attendance, payslips, benefits, employee policy",
    "finance": "Reimbursements, expenses, invoices, the salary process",
    "facilities": "Rooms, desks, electricity, cleaning, air conditioning, office repairs",
}
PRIORITIES = {
    "low": "A general question or a non-urgent request",
    "medium": "One person is blocked or a service is impaired",
    "high": "A broad outage, a security concern, or work completely stopped",
}
CLARIFY_QUESTION = "Which system, policy or place is this about, and what exactly happens?"
UNCLEAR_CUTOFF = 0.8  # in testing, clear tickets scored up to 0.78 and most vague ones 0.86 or more


def choice(instructions: str, criteria: dict[str, str]) -> dict:
    return {"type": "choice", "instructions": instructions, "criteria": criteria}


def build_questions() -> dict:
    questions = {
        "department": choice("Which department should handle this ticket?", DEPARTMENTS),
        "priority": choice("How urgent is this ticket?", PRIORITIES),
        "unclear": {
            "type": "noul",
            "instructions": "Is the ticket too vague to know what the user needs?",
        },
    }
    for dept, categories in CATEGORIES.items():
        questions[f"category_{dept}"] = choice(
            f"If this were a {dept} ticket, which category fits best?",
            {c: c.replace("_", " ") for c in categories},
        )
    return questions


@traceable(run_type="llm")
def decide(title: str, description: str) -> dict:
    """Make one request to Jev and return its answers."""
    key = settings.typesafe_api_key.get_secret_value()
    if not key:
        raise RuntimeError("TYPESAFE_API_KEY is not set")
    response = httpx.post(
        f"{settings.typesafe_base_url}/v1/systemone",
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": settings.triage_model,
            "state": {"title": title, "description": description},
            "questions": build_questions(),
        },
        timeout=settings.triage_timeout_seconds,
    )
    response.raise_for_status()
    return response.json()["answers"]


def to_triage(answers: dict) -> TicketTriage:
    """Convert Jev's answers. Anything unexpected raises, which triggers the fallback."""
    department, priority = answers["department"], answers["priority"]
    dept, prio = department["choice"], priority["choice"]
    category = answers[f"category_{dept}"]["choice"]
    if category not in CATEGORIES[dept]:
        raise ValueError("unexpected category")
    unclear = answers["unclear"]["noul"] >= UNCLEAR_CUTOFF
    dept_p, prio_p = department["probabilities"][dept], priority["probabilities"][prio]
    return TicketTriage(
        department=dept,
        category=category,
        priority=prio,
        confidence=department["confidence"],
        needs_clarification=unclear,
        clarification_question=CLARIFY_QUESTION if unclear else None,
        reasoning_summary=(
            f"Jev chose {dept} (p={dept_p:.2f}) and priority {prio} (p={prio_p:.2f})."
        ),
    )
