"""Keyword triage, used when Jev is unavailable."""

import re

from app.schemas.triage import Department, TicketTriage

# keyword -> category, using the same categories as Jev
KEYWORDS: dict[Department, dict[str, str]] = {
    "it": {
        "vpn": "vpn_network", "wifi": "vpn_network", "wi-fi": "vpn_network",
        "email": "email", "password": "account_password", "login": "account_password",
        "account": "account_password", "sso": "account_password", "laptop": "hardware",
        "computer": "hardware", "desktop": "hardware", "monitor": "hardware",
        "software": "software", "install": "software", "printer": "printer",
    },
    "hr": {
        "leave": "leave", "vacation": "leave", "holiday": "leave", "sick": "leave",
        "maternity": "leave", "paternity": "leave", "attendance": "attendance",
        "payslip": "payslip", "benefit": "benefits", "onboarding": "policy",
    },
    "finance": {
        "reimbursement": "reimbursement", "refund": "reimbursement", "expense": "expense",
        "receipt": "expense", "invoice": "invoice", "payment": "invoice", "salary": "salary",
    },
    "facilities": {
        "air conditioning": "air_conditioning", "heating": "air_conditioning",
        "electricity": "electricity", "power": "electricity", "light": "electricity",
        "cleaning": "cleaning", "toilet": "cleaning", "room": "room_booking",
        "desk": "maintenance", "chair": "maintenance", "leak": "maintenance",
        "door": "maintenance", "parking": "maintenance",
    },
}  # fmt: skip
HIGH = ["outage", "is down", "are down", "everyone", "all users", "whole office", "entire office"]
MEDIUM = ["can't", "cannot", "won't", "unable", "blocked", "error", "not working", "broken"]
CLARIFY_QUESTION = "Could you add a few more details about what you need help with?"


def has_word(text: str, word: str) -> bool:
    """Match whole words and plurals, so "desk" does not match "desktop"."""
    return re.search(rf"\b{re.escape(word)}s?\b", text) is not None


def find_priority(text: str) -> str:
    if any(has_word(text, w) for w in HIGH):
        return "high"
    return "medium" if any(has_word(text, w) for w in MEDIUM) else "low"


def classify(title: str, description: str) -> TicketTriage:
    text = f"{title} {description}".lower().replace("’", "'")
    hits = {
        dept: [category for word, category in words.items() if has_word(text, word)]
        for dept, words in KEYWORDS.items()
    }
    best, second = sorted(hits, key=lambda dept: len(hits[dept]), reverse=True)[:2]
    top = len(hits[best])

    if top == 0:
        return TicketTriage(
            department="it",
            category="unknown",
            priority=find_priority(text),
            confidence=0.2,
            needs_clarification=True,
            clarification_question=CLARIFY_QUESTION,
            reasoning_summary="No department keywords matched (keyword fallback).",
        )

    # A tie gets low confidence, so the routing rules ask for clarification.
    tie = top == len(hits[second])
    return TicketTriage(
        department=best,
        category=hits[best][0],
        priority=find_priority(text),
        confidence=0.4 if tie else min(0.5 + 0.1 * top, 0.9),
        reasoning_summary=f"Matched {best} keywords (keyword fallback).",
    )
