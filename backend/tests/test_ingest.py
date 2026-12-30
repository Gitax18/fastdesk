import pytest
from sqlalchemy import func, select

from app.db.models import KnowledgeChunk
from app.rag import embeddings
from app.rag.ingest import ingest_all, ingest_if_changed, read_chunks, split_text
from app.schemas.triage import CATEGORIES


def count(db) -> int:
    return db.scalar(select(func.count()).select_from(KnowledgeChunk))


def test_every_department_has_two_documents():
    files = {(chunk.department, chunk.source_file) for chunk in read_chunks()}
    assert [sum(d == dept for d, _ in files) for dept in CATEGORIES] == [2, 2, 2, 2]


def test_each_passage_is_one_section():
    text = "# Title\n\nIntro\n\n## One\n\nA\n\n## Two\n\nB"
    assert split_text(text) == ["## One\n\nA", "## Two\n\nB"]


@pytest.mark.db
def test_ingest_twice_does_not_duplicate(db):
    assert ingest_all(db) == ingest_all(db) == count(db) > 0


@pytest.mark.db
def test_startup_ingest_only_runs_when_documents_changed(db, monkeypatch):
    ingest_if_changed(db)
    loaded = count(db)
    assert loaded > 0
    monkeypatch.setattr(embeddings, "embed_passages", lambda _: pytest.fail("should not run"))
    ingest_if_changed(db)
    assert count(db) == loaded

    monkeypatch.undo()
    db.scalars(select(KnowledgeChunk).limit(1)).one().content = "An old version"
    ingest_if_changed(db)
    assert "An old version" not in db.scalars(select(KnowledgeChunk.content)).all()


@pytest.mark.db
def test_startup_survives_a_broken_model(db, monkeypatch):
    def broken(_):
        raise RuntimeError("download failed")

    monkeypatch.setattr(embeddings, "embed_passages", broken)
    ingest_if_changed(db)
    assert count(db) == 0
