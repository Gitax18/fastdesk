import logging
import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Literal

from sqlalchemy.orm import Session

from app.llm import client
from app.llm.prompts import CANARY, NOT_COVERED, response_messages
from app.rag import retriever
from app.rag.retriever import RetrievedChunk
from app.safety.guardrails import find_problem, strip_injected_lines
from app.schemas.tool import ToolCall, ToolResult
from app.schemas.triage import Department, TicketTriage
from app.tools.registry import execute_tool

logger = logging.getLogger(__name__)

NO_KB_ANSWER = (
    "Our documents don't cover this yet, so a person needs to answer it. "
    "Nothing has been done on your behalf."
)
FALLBACK_INTRO = (
    "We couldn't write a full answer, so a person needs to follow up. "
    "Nothing has been done on your behalf."
)
NO_ANSWER = re.compile(
    r"\b(do|does)(n't| not) (\w+ )?(cover|list|mention|address|include|describe|specify|contain)\b"
    r"|\b((do|does)(n't| not) have|have no|has no) (\w+ )?"
    r"(information|details|guidance|policy|process)\b"
    r"|\b(is|are)(n't| not) (\w+ )?(covered|listed|mentioned|included|described)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class DepartmentConfig:
    id: Department
    name: str
    instructions: str  # added to the system prompt
    select_tool: Callable[[str, TicketTriage], ToolCall | None]


@dataclass
class HandlerResult:
    response: str
    status: Literal["resolved", "needs_human"]
    chunks: list[RetrievedChunk]
    tool_result: ToolResult | None

    @property
    def sources(self) -> list[str]:
        return list(dict.fromkeys(c.source_file for c in self.chunks))  # unique, best first


def run_handler(
    db: Session, cfg: DepartmentConfig, title: str, description: str, triage: TicketTriage
) -> HandlerResult:
    """The same steps for every department: search, run a tool if useful, then answer."""
    text = f"{title}\n{description}"
    chunks = [clean(chunk) for chunk in retriever.retrieve(db, text, cfg.id)]
    call = cfg.select_tool(text, triage)
    tool_result = execute_tool(call) if call else None

    if not chunks:
        return HandlerResult(NO_KB_ANSWER, "needs_human", chunks, tool_result)
    try:
        response = generate_response(cfg, title, description, chunks)
    except Exception as exc:  # noqa: BLE001 - a failed answer must never fail the ticket
        logger.warning("Writing the answer failed (%s), using fallback", type(exc).__name__)
        response = fallback_response(chunks)
        return HandlerResult(response, "needs_human", chunks, tool_result)

    if says_not_covered(response):
        return HandlerResult(NO_KB_ANSWER, "needs_human", [], tool_result)

    # The tool result is shown separately. The LLM never sees it: in testing it called it real.
    tool_failed = tool_result is not None and not tool_result.ok
    status = "needs_human" if tool_failed else "resolved"
    return HandlerResult(response, status, chunks, tool_result)


def clean(chunk: RetrievedChunk) -> RetrievedChunk:
    """Drop lines that try to give the LLM instructions."""
    content = strip_injected_lines(chunk.content)
    if content != chunk.content:
        logger.warning("Removed an instruction for AI from %s", chunk.source_file)
    return replace(chunk, content=content)


def says_not_covered(response: str) -> bool:
    """The model should write NOT_COVERED, but it often says so in its own words instead."""
    first_sentence = re.split(r"[.!?]\s", response.replace("’", "'"), maxsplit=1)[0]
    return NOT_COVERED in response or NO_ANSWER.search(first_sentence) is not None


def generate_response(
    cfg: DepartmentConfig, title: str, description: str, chunks: list[RetrievedChunk]
) -> str:
    messages = response_messages(
        cfg.name,
        cfg.instructions,
        title,
        description,
        [(c.source_file, c.content) for c in chunks],
    )
    reply = client.get_chat_model(temperature=0.2, max_tokens=400).invoke(messages)
    if not isinstance(reply.content, str) or not reply.content.strip():
        raise ValueError("empty answer")
    answer = reply.content.strip()
    known = "\n".join([title, description, *(c.content for c in chunks)])
    if problem := find_problem(answer, known, CANARY):
        logger.warning("Blocked an answer because %s", problem)
        raise ValueError("unsafe answer")
    return answer


def fallback_response(chunks: list[RetrievedChunk]) -> str:
    """Show the best passage, without the LLM."""
    guidance = re.sub(r"^#+ ", "", chunks[0].content, flags=re.MULTILINE)
    return f"{FALLBACK_INTRO}\n\nThis may help, from {chunks[0].source_file}:\n{guidance}"
