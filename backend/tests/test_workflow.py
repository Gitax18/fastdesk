import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.models import AgentRun, Ticket
from app.departments import base
from app.main import app
from app.rag import retriever
from app.rag.retriever import RetrievedChunk
from app.schemas.triage import TicketTriage
from app.services import tickets as service
from app.triage import classifier
from app.workflow import nodes
from app.workflow.graph import run_ticket

DEPARTMENTS = ["it", "hr", "finance", "facilities"]


@pytest.fixture
def triage(monkeypatch):
    """Set what triage returns, and make every written answer work."""

    def set_triage(**changes):
        values = {"department": "it", "category": "email", "priority": "low", "confidence": 0.9}
        result = TicketTriage(**values | {"reasoning_summary": "x"} | changes)
        monkeypatch.setattr(classifier, "classify", lambda *_: (result, "jev"))

    chunk = RetrievedChunk("a.md", 0, "Some guidance.", 0.8)
    monkeypatch.setattr(retriever, "retrieve", lambda *_: [chunk])
    monkeypatch.setattr(base, "generate_response", lambda cfg, *_: f"Answer from {cfg.id}")
    return set_triage


@pytest.mark.parametrize("department", DEPARTMENTS)
def test_each_department_answers_its_own_tickets(triage, department):
    triage(department=department)
    result = run_ticket(None, "Question", "How does this work?")
    assert (result["status"], result["response"]) == ("resolved", f"Answer from {department}")
    assert result["sources"] == ["a.md"]


@pytest.mark.parametrize(
    "question, expected", [("Which app?", "Which app?"), (None, nodes.CLARIFY_MESSAGE)]
)
def test_unclear_ticket_asks_a_question_and_is_not_resolved(triage, question, expected):
    triage(needs_clarification=True, clarification_question=question)
    result = run_ticket(None, "Help", "It does not work.")
    assert (result["status"], result["response"]) == ("needs_human", expected)
    assert "sources" not in result


def test_sensitive_ticket_is_escalated_with_high_priority(triage):
    triage()
    result = run_ticket(None, "Strange mail", "I think I was hacked.")
    assert (result["status"], result["triage"].priority) == ("needs_human", "high")
    assert result["response"] == nodes.ESCALATE_MESSAGE


@pytest.mark.db
@pytest.mark.parametrize("broken", ["run_ticket", "save_result"])
def test_unexpected_error_gives_the_ticket_to_a_person(client, db, monkeypatch, broken):
    def fail(*_):
        raise RuntimeError("boom")

    monkeypatch.setattr(service, broken, fail)
    created = client.post("/tickets", json={"title": "Printer", "description": "It is jammed."})
    assert created.status_code == 201
    ticket = created.json()
    assert (ticket["status"], ticket["response"]) == ("needs_human", service.ERROR_MESSAGE)
    assert ticket["triage_source"] is None
    run = db.scalars(select(AgentRun).where(AgentRun.ticket_id == ticket["id"])).one()
    assert run.execution_status == "error"


@pytest.mark.db
def test_interrupted_tickets_go_to_a_person(db):
    statuses = ["open", "in_progress", "resolved"]
    db.add_all([Ticket(title=s, description="Some text", status=s) for s in statuses])
    service.release_stuck_tickets(db)
    found = {t.title: t.status for t in db.scalars(select(Ticket))}
    assert found == {"open": "needs_human", "in_progress": "needs_human", "resolved": "resolved"}


def test_server_error_is_readable_by_the_web_page(monkeypatch):
    def fail(*_):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(service, "list_tickets", fail)
    origin = "http://localhost:5173"
    response = TestClient(app).get("/tickets", headers={"Origin": origin})
    assert response.status_code == 500
    assert response.json()["detail"].startswith("Something went wrong")
    assert response.headers["access-control-allow-origin"] == origin
