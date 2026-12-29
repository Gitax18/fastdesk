import pytest

pytestmark = pytest.mark.db

VPN = {"title": "VPN is not connecting", "description": "I get an authentication error."}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "db": "ok"}


def test_create_and_get_ticket(client):
    created = client.post("/tickets", json=VPN)
    assert created.status_code == 201
    ticket = created.json()
    assert ticket["title"] == VPN["title"]
    assert ticket["status"] == "open"
    assert client.get(f"/tickets/{ticket['id']}").json() == ticket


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
    "title, description, department, priority, status",
    [
        ("VPN error", "I cannot connect to the VPN from home.", "it", "medium", "open"),
        ("Phishing?", "I clicked a link and typed my password.", "it", "high", "needs_human"),
        ("Help", "Something is wrong, please help.", "it", "low", "needs_human"),
    ],
)
def test_ticket_is_triaged(client, title, description, department, priority, status):
    ticket = client.post("/tickets", json={"title": title, "description": description}).json()
    assert (ticket["department"], ticket["priority"]) == (department, priority)
    assert ticket["status"] == status
    assert ticket["triage_source"] == "fallback"
    assert bool(ticket["response"]) == (status == "needs_human")
