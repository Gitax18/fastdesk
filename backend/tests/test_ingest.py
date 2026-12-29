import pytest
from sqlalchemy import func, select

from app.db.models import KnowledgeChunk
from app.rag import embeddings
from app.rag.ingest import ingest_all, ingest_if_empty, read_chunks
from app.schemas.triage import CATEGORIES


def count(db) -> int:
    return db.scalar(select(func.count()).select_from(KnowledgeChunk))


def test_every_department_has_two_documents():
    files = {(chunk.department, chunk.source_file) for chunk in read_chunks()}
    assert [sum(d == dept for d, _ in files) for dept in CATEGORIES] == [2, 2, 2, 2]


@pytest.mark.db
def test_ingest_twice_does_not_duplicate(db):
    assert ingest_all(db) == ingest_all(db) == count(db) > 0


@pytest.mark.db
def test_startup_ingest_only_runs_when_empty(db, monkeypatch):
    ingest_if_empty(db)
    loaded = count(db)
    assert loaded > 0
    monkeypatch.setattr(embeddings, "embed_passages", lambda _: pytest.fail("should not run"))
    ingest_if_empty(db)
    assert count(db) == loaded


@pytest.mark.db
def test_startup_survives_a_broken_model(db, monkeypatch):
    def broken(_):
        raise RuntimeError("download failed")

    monkeypatch.setattr(embeddings, "embed_passages", broken)
    ingest_if_empty(db)
    assert count(db) == 0
