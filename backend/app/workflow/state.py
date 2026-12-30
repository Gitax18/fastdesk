from dataclasses import dataclass
from typing import TypedDict

from sqlalchemy.orm import Session

from app.rag.retriever import RetrievedChunk
from app.schemas.tool import ToolResult
from app.schemas.triage import TicketTriage, TriageSource


class TicketState(TypedDict, total=False):
    """What the steps pass along. Each step returns only the parts that it sets."""

    title: str
    description: str
    triage: TicketTriage
    triage_source: TriageSource
    chunks: list[RetrievedChunk]
    sources: list[str]
    tool_result: ToolResult | None
    response: str
    status: str


@dataclass
class Context:
    """Things the steps need that aren't ticket data."""

    db: Session
