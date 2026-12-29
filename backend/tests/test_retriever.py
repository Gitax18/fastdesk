import pytest

from app.config import settings
from app.db.models import KnowledgeChunk
from app.rag import embeddings
from app.rag.retriever import retrieve

pytestmark = pytest.mark.db


@pytest.fixture(autouse=True)
def chunks(db, monkeypatch):
    monkeypatch.setattr(settings, "retrieval_min_score", 0.1)
    for department, source, content in [
        ("it", "vpn-guide.md", "reset your vpn password and reconnect"),
        ("it", "laptop.md", "restart a slow laptop"),
        ("finance", "expense-faq.md", "vpn password manager costs can be claimed"),
    ]:
        vector = embeddings.embed_query(content)
        db.add(
            KnowledgeChunk(
                department=department,
                source_file=source,
                chunk_index=0,
                content=content,
                embedding=vector,
            )
        )
    db.commit()


@pytest.fixture
def broken_model(monkeypatch):
    def broken(_):
        raise RuntimeError("model unavailable")

    monkeypatch.setattr(embeddings, "embed_query", broken)


@pytest.mark.parametrize("mode", ["vector", "keyword"])
def test_only_the_given_department_is_searched(db, request, mode):
    if mode == "keyword":
        request.getfixturevalue("broken_model")
    sources = {
        dept: [c.source_file for c in retrieve(db, "vpn password", dept)]
        for dept in ("it", "finance", "hr")
    }
    assert sources == {"it": ["vpn-guide.md"], "finance": ["expense-faq.md"], "hr": []}


@pytest.mark.usefixtures("broken_model")
@pytest.mark.parametrize("query", ["'); DROP TABLE tickets; --", "& | ! :*", "😀", "the and"])
def test_keyword_search_handles_odd_text(db, query):
    assert retrieve(db, query, "it") == []


def test_weak_matches_are_dropped(db, monkeypatch):
    monkeypatch.setattr(settings, "retrieval_min_score", 0.99)
    assert retrieve(db, "vpn password", "it") == []


def test_best_match_comes_first_and_k_limits_results(db):
    results = retrieve(db, "restart laptop vpn", "it")
    assert [c.source_file for c in results] == ["laptop.md", "vpn-guide.md"]
    assert results[0].score > results[1].score
    assert len(retrieve(db, "restart laptop vpn", "it", k=1)) == 1
