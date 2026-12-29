import pytest

from app.schemas.triage import CATEGORIES
from app.triage.fallback import KEYWORDS, classify


@pytest.mark.parametrize(
    "title, description, department, category",
    [
        ("Laptop won't start", "It shows a black screen.", "it", "hardware"),
        ("Desktop is slow", "My desktop takes ages to start.", "it", "hardware"),
        ("Leave question", "How many days of sick leave do I get?", "hr", "leave"),
        ("Reimbursement", "My travel claim RMB-1001 is pending.", "finance", "reimbursement"),
        ("AC", "The air conditioning in room 4B is broken.", "facilities", "air_conditioning"),
    ],
)
def test_each_department_can_be_selected(title, description, department, category):
    triage = classify(title, description)
    assert (triage.department, triage.category) == (department, category)
    assert triage.confidence >= 0.6


def test_no_match_asks_for_clarification():
    triage = classify("Help", "Something is wrong, please help.")
    assert triage.needs_clarification and triage.clarification_question


def test_tie_between_departments_has_low_confidence():
    assert classify("Question", "An email about my payslip.").confidence < 0.6


@pytest.mark.parametrize(
    "text, priority",
    [("VPN is down", "high"), ("I can’t open the VPN", "medium"), ("VPN question", "low")],
)
def test_priority(text, priority):
    assert classify(text, "").priority == priority


def test_keyword_categories_are_valid():
    for department, words in KEYWORDS.items():
        assert set(words.values()) <= set(CATEGORIES[department])
