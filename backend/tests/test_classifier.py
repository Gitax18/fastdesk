import httpx
import pytest
from pydantic import SecretStr

from app.config import settings
from app.schemas.triage import CATEGORIES
from app.triage import classifier, jev

VPN = ("VPN broken", "I cannot connect to the VPN from home.")


def jev_answers(dept="hr", unclear=0.05, **overrides) -> dict:
    """Canned answers in the shape documented by TypeSafe."""

    def pick(option):
        return {
            "type": "choice",
            "choice": option,
            "confidence": 0.9,
            "probabilities": {option: 0.95},
        }

    answers = {"department": pick(dept), "priority": pick("low")}
    answers["unclear"] = {"type": "noul", "noul": unclear}
    answers |= {f"category_{d}": pick(c[0]) for d, c in CATEGORIES.items()}
    return answers | {name: pick(option) for name, option in overrides.items()}


def test_jev_answers_become_a_triage(monkeypatch):
    monkeypatch.setattr(jev, "decide", lambda *_: jev_answers())
    triage, source = classifier.classify("Leave", "How much leave do I have?")
    assert source == "jev"
    assert (triage.department, triage.category, triage.priority) == ("hr", "leave", "low")
    assert triage.confidence == 0.9
    assert not triage.needs_clarification


def test_unclear_answer_asks_for_clarification():
    triage = jev.to_triage(jev_answers(unclear=0.8))
    assert triage.needs_clarification and triage.clarification_question
    assert not jev.to_triage(jev_answers(unclear=0.6)).needs_clarification


@pytest.mark.parametrize(
    "answers",
    [{}, jev_answers(dept="legal"), jev_answers(priority="urgent"), jev_answers(category_hr="x")],
)
def test_unexpected_answers_use_the_fallback(monkeypatch, answers):
    monkeypatch.setattr(jev, "decide", lambda *_: answers)
    triage, source = classifier.classify(*VPN)
    assert (triage.department, source) == ("it", "fallback")


def test_missing_key_uses_the_fallback():
    assert classifier.classify(*VPN)[1] == "fallback"


@pytest.mark.parametrize("failure", ["timeout", 401, 500])
def test_failed_request_uses_the_fallback(monkeypatch, failure):
    def post(url, **kwargs):
        if failure == "timeout":
            raise httpx.TimeoutException("slow")
        return httpx.Response(failure, request=httpx.Request("POST", url))

    monkeypatch.setattr(settings, "typesafe_api_key", SecretStr("test"))
    monkeypatch.setattr(httpx, "post", post)
    assert classifier.classify(*VPN)[1] == "fallback"


def test_request_matches_the_api(monkeypatch):
    sent = {}

    def post(url, **kwargs):
        sent.update(kwargs, url=url)
        request = httpx.Request("POST", url)
        return httpx.Response(200, json={"answers": jev_answers()}, request=request)

    monkeypatch.setattr(settings, "typesafe_api_key", SecretStr("test"))
    monkeypatch.setattr(httpx, "post", post)
    assert classifier.classify(*VPN)[1] == "jev"
    assert sent["url"].endswith("/v1/systemone")
    assert sent["headers"] == {"Authorization": "Bearer test"}
    assert sent["json"]["state"] == {"title": VPN[0], "description": VPN[1]}
    assert set(sent["json"]["questions"]) == set(jev_answers())
