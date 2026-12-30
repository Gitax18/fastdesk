import logging
import re
from dataclasses import dataclass

from langsmith import traceable
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import KnowledgeChunk
from app.rag import embeddings
from app.schemas.triage import Department

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RetrievedChunk:
    source_file: str
    chunk_index: int
    content: str
    score: float


@traceable(
    run_type="retriever",
    process_inputs=lambda inputs: {k: v for k, v in inputs.items() if k != "db"},
)
def retrieve(db: Session, query: str, department: Department, k: int = 3) -> list[RetrievedChunk]:
    """Find the best chunks, searching only the given department's documents."""
    try:
        vector = embeddings.embed_query(query)
    except Exception as exc:  # noqa: BLE001 - keyword search still works without the model
        logger.warning("Embedding failed (%s), using keyword search", type(exc).__name__)
        return keyword_search(db, query, department, k)
    return vector_search(db, vector, department, k)


def vector_search(
    db: Session, vector: list[float], department: Department, k: int
) -> list[RetrievedChunk]:
    distance = KnowledgeChunk.embedding.cosine_distance(vector)
    rows = db.execute(
        select(KnowledgeChunk, 1 - distance)
        .where(KnowledgeChunk.department == department)
        .order_by(distance)
        .limit(k)
    )
    return [to_result(c, score) for c, score in rows if score >= settings.retrieval_min_score]


def keyword_search(
    db: Session, query: str, department: Department, k: int
) -> list[RetrievedChunk]:
    words = re.findall(r"[a-z]{3,}", query.lower())  # letters only, so safe in a tsquery
    if not words:
        return []
    document = func.to_tsvector("english", KnowledgeChunk.content)
    search = func.to_tsquery("english", " | ".join(words))  # match any of the words
    rank = func.ts_rank(document, search)
    rows = db.execute(
        select(KnowledgeChunk, rank)
        .where(KnowledgeChunk.department == department, document.op("@@")(search))
        .order_by(rank.desc())
        .limit(k)
    )
    return [to_result(chunk, score) for chunk, score in rows]


def to_result(chunk: KnowledgeChunk, score: float) -> RetrievedChunk:
    return RetrievedChunk(chunk.source_file, chunk.chunk_index, chunk.content, round(score, 3))
