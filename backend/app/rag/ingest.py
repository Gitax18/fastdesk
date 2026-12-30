"""Load knowledge/<department>/*.md into the database.

Run from backend/ after editing the documents: uv run python -m app.rag.ingest
"""

import logging
import re
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.init_db import init_db
from app.db.models import KnowledgeChunk
from app.db.session import SessionLocal, engine
from app.rag import embeddings
from app.schemas.triage import CATEGORIES

logger = logging.getLogger(__name__)
KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "knowledge"


def split_text(text: str) -> list[str]:
    """One passage per "## " section. Passages that mix topics are harder to find."""
    return [part.strip() for part in re.split(r"^(?=## )", text, flags=re.MULTILINE)[1:]]


def read_chunks() -> list[KnowledgeChunk]:
    return [
        KnowledgeChunk(department=dept, source_file=path.name, chunk_index=i, content=text)
        for dept in CATEGORIES
        for path in sorted((KNOWLEDGE_DIR / dept).glob("*.md"))
        for i, text in enumerate(split_text(path.read_text(encoding="utf-8")))
    ]


def ingest_all(db: Session) -> int:
    """Replace the whole knowledge base in one transaction, so re-running is safe."""
    chunks = read_chunks()
    vectors = embeddings.embed_passages([chunk.content for chunk in chunks])
    for chunk, vector in zip(chunks, vectors, strict=True):
        chunk.embedding = vector
    db.execute(delete(KnowledgeChunk))
    db.add_all(chunks)
    db.commit()
    return len(chunks)


def ingest_if_changed(db: Session) -> None:
    """Used at startup. A failure is logged so the API can still accept tickets."""
    stored = db.execute(select(KnowledgeChunk.source_file, KnowledgeChunk.content))
    if {tuple(row) for row in stored} == {(c.source_file, c.content) for c in read_chunks()}:
        return
    try:
        logger.info("Loaded %d knowledge chunks", ingest_all(db))
    except Exception:
        db.rollback()
        logger.exception("Could not load the knowledge base")


if __name__ == "__main__":
    init_db(engine)
    with SessionLocal() as session:
        print(f"Loaded {ingest_all(session)} chunks")
