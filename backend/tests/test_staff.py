import pytest
from pydantic import SecretStr
from sqlalchemy import inspect, text

from app.config import settings
from app.db.init_db import init_db
from app.db.models import Ticket
from app.services import staff_auth

pytestmark = pytest.mark.db

PASSWORD = "test-password-é"


@pytest.fixture(autouse=True)
def staff_password(monkeypatch):
    monkeypatch.setattr(settings, "staff_password", SecretStr(PASSWORD))
    staff_auth.sessions.clear()
    staff_auth.failures.clear()


def login(client, password=PASSWORD):
    return client.post("/staff/login", json={"password": password})


@pytest.fixture
def staff(client):
    return {"Authorization": f"Bearer {login(client).json()['token']}"}


def add(db, title, **fields) -> int:
    values = {"department": "it", "priority": "low", "status": "needs_human"} | fields
    ticket = Ticket(title=title, description="Some details here.", **values)
    db.add(ticket)
    db.commit()
    return ticket.id


@pytest.mark.parametrize(
    "method, path",
    [("GET", "/staff/tickets"), ("POST", "/staff/tickets/1/reply"), ("POST", "/staff/logout")],
)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}])
def test_staff_routes_need_a_session(client, method, path, headers):
    response = client.request(method, path, json={"reply": "Hello"}, headers=headers)
    assert response.status_code == 401


def test_wrong_password_is_rejected_then_slowed_down(client):
    for _ in range(staff_auth.MAX_FAILURES):
        assert login(client, "nope").status_code == 401
    assert login(client).status_code == 429  # even the right password has to wait


@pytest.mark.parametrize("password", ["", PASSWORD])
def test_no_password_set_keeps_the_dashboard_off(client, monkeypatch, password):
    monkeypatch.setattr(settings, "staff_password", SecretStr(""))
    assert login(client, password).status_code == 503


def test_sessions_end(client, staff, monkeypatch):
    assert client.get("/staff/tickets", headers=staff).status_code == 200
    assert client.post("/staff/logout", headers=staff).status_code == 200
    assert client.get("/staff/tickets", headers=staff).status_code == 401

    monkeypatch.setattr(staff_auth, "SESSION_SECONDS", -1)
    expired = {"Authorization": f"Bearer {login(client).json()['token']}"}
    assert client.get("/staff/tickets", headers=expired).status_code == 401


def test_queue_is_urgent_first_and_filtered(client, db, staff):
    add(db, "Low")
    add(db, "High", priority="high", department="hr")
    add(db, "Medium", priority="medium")
    add(db, "Low, later")
    add(db, "Done", status="resolved")

    def titles(query):
        return [t["title"] for t in client.get(f"/staff/tickets{query}", headers=staff).json()]

    assert titles("?status=needs_human") == ["High", "Medium", "Low", "Low, later"]
    assert titles("?status=needs_human&department=hr") == ["High"]
    assert len(titles("")) == 5
    assert client.get("/staff/tickets?status=nope", headers=staff).status_code == 422


def test_reply_resolves_the_ticket_and_reaches_the_user(client, db, staff):
    ticket_id = add(db, "Help", response="Which system is this about?")
    path = f"/staff/tickets/{ticket_id}/reply"
    assert client.post(path, json={"reply": "  "}, headers=staff).status_code == 422
    assert client.post(path, json={"reply": " Try this. "}, headers=staff).status_code == 200
    ticket = client.get(f"/tickets/{ticket_id}").json()
    assert (ticket["status"], ticket["staff_reply"]) == ("resolved", "Try this.")
    assert ticket["response"] == "Which system is this about?"
    missing = client.post("/staff/tickets/999999/reply", json={"reply": "Hello"}, headers=staff)
    assert missing.status_code == 404


def test_older_databases_get_the_new_column(test_engine):
    with test_engine.begin() as conn:
        conn.execute(text("ALTER TABLE tickets DROP COLUMN staff_reply"))
    init_db(test_engine)
    assert "staff_reply" in {c["name"] for c in inspect(test_engine).get_columns("tickets")}
