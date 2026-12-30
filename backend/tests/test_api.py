import pytest
from sqlalchemy import select

from app.db.models import AgentRun
from app.departments import base
from app.rag import retriever
from app.rag.retriever import RetrievedChunk

pytestmark = pytest.mark.db

VPN = {"title": "VPN is not connecting", "description": "I get an authentication error."}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "db": "ok"}


def test_create_and_get_ticket(client):
    created = client.post("/tickets", json=VPN)
    assert created.status_code == 201
    ticket = created.json()
    assert ticket["title"] == VPN["title"]
    assert ticket["status"] == "needs_human"  # no LLM key in tests, so no written answer
    assert client.get(f"/tickets/{ticket['id']}").json() == ticket


def test_secrets_are_removed_before_saving(client):
    text = "I can't log in. My password: hunter22"
    ticket = client.post("/tickets", json={"title": "Login", "description": text}).json()
    assert ticket["description"] == "I can't log in. My password: [removed]"


def test_list_is_newest_first_and_limited(client):
    ids = [client.post("/tickets", json=VPN).json()["id"] for _ in range(3)]
    assert [t["id"] for t in client.get("/tickets").json()] == ids[::-1]
    assert [t["id"] for t in client.get("/tickets?limit=1").json()] == [ids[-1]]


def test_missing_ticket_returns_404(client):
    assert client.get("/tickets/999999").status_code == 404


@pytest.mark.parametrize(
    "change", [{"title": "  a  "}, {"title": "x" * 201}, {"description": "short"}]
)
def test_invalid_ticket_is_rejected(client, change):
    assert client.post("/tickets", json=VPN | change).status_code == 422


def test_limit_above_100_is_rejected(client):
    assert client.get("/tickets?limit=101").status_code == 422


@pytest.mark.parametrize(
    "title, description, priority, response",
    [
        (
            "VPN error",
            "I cannot connect to the VPN from home.",
            "medium",
            "person needs to answer it",
        ),
        ("Phishing?", "I clicked a link and typed my password.", "high", "looks sensitive"),
        ("Help", "Something is wrong, please help.", "low", "more details"),
    ],
)
def test_ticket_is_triaged(client, title, description, priority, response):
    ticket = client.post("/tickets", json={"title": title, "description": description}).json()
    assert (ticket["department"], ticket["priority"]) == ("it", priority)
    assert ticket["status"] == "needs_human"
    assert ticket["triage_source"] == "fallback"
    assert response in ticket["response"]


def test_written_answer_and_its_run_are_saved(client, db, monkeypatch):
    chunk = RetrievedChunk("vpn-guide.md", 0, "Reset your password.", 0.8)
    monkeypatch.setattr(retriever, "retrieve", lambda *_: [chunk])
    monkeypatch.setattr(base, "generate_response", lambda *_: "Try this.")
    ticket = client.post("/tickets", json=VPN).json()
    assert (ticket["status"], ticket["response"]) == ("resolved", "Try this.")
    assert ticket["sources"] == ["vpn-guide.md"]
    assert ticket["tool_result"]["message"].startswith("[DEMO] The VPN service")
    assert client.get(f"/tickets/{ticket['id']}").json() == ticket

    run = db.scalars(select(AgentRun).where(AgentRun.ticket_id == ticket["id"])).one()
    assert (run.tool_name, run.sources) == ("check_demo_service_status", ["vpn-guide.md"])
    assert run.tool_result["simulated"] is True
