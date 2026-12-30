import logging
from collections.abc import Sequence

from sqlalchemy import case, select, update
from sqlalchemy.orm import Session

from app.db.models import AgentRun, Ticket
from app.safety.guardrails import redact
from app.schemas.ticket import TicketCreate, TicketDetail
from app.schemas.tool import ToolResult
from app.workflow.graph import run_ticket
from app.workflow.state import TicketState

logger = logging.getLogger(__name__)

ERROR_MESSAGE = (
    "Something went wrong while we handled this ticket, so a person needs to look at it. "
    "Your ticket is saved."
)


def process_ticket(db: Session, payload: TicketCreate) -> TicketDetail:
    ticket = Ticket(
        title=redact(payload.title), description=redact(payload.description), status="in_progress"
    )
    db.add(ticket)
    db.commit()  # keep the ticket whatever happens next
    try:
        save_result(db, ticket, run_ticket(db, ticket.title, ticket.description))
    except Exception as exc:  # noqa: BLE001 - a ticket must never stay stuck in progress
        logger.error("Ticket %s failed (%s)", ticket.id, type(exc).__name__)
        db.rollback()
        ticket.status, ticket.response = "needs_human", ERROR_MESSAGE
        db.add(AgentRun(ticket_id=ticket.id, triage_source="none", execution_status="error"))
        db.commit()
    return to_detail(db, ticket)


def save_result(db: Session, ticket: Ticket, result: TicketState) -> None:
    triage, tool = result["triage"], result.get("tool_result")
    ticket.department = triage.department
    ticket.category = triage.category
    ticket.confidence = triage.confidence
    ticket.priority = triage.priority
    ticket.status = result["status"]
    ticket.response = result["response"]
    run = AgentRun(
        ticket_id=ticket.id,
        department=triage.department,
        triage_source=result["triage_source"],
        tool_name=tool.tool if tool else None,
        tool_result=tool.model_dump() if tool else None,
        sources=result.get("sources", []),
        execution_status="ok",
    )
    db.add(run)
    db.commit()
    logger.info(
        "Ticket %s: department=%s triage=%s tool=%s status=%s",
        ticket.id, run.department, run.triage_source, run.tool_name, ticket.status,
    )  # fmt: skip


def release_stuck_tickets(db: Session) -> None:
    """Give tickets that a crash or restart interrupted to a person."""
    stuck = update(Ticket).where(Ticket.status.in_(["open", "in_progress"]))
    db.execute(stuck.values(status="needs_human", response=ERROR_MESSAGE))
    db.commit()


def list_tickets(db: Session, limit: int = 50) -> Sequence[Ticket]:
    return db.scalars(select(Ticket).order_by(Ticket.id.desc()).limit(limit)).all()


def get_ticket(db: Session, ticket_id: int) -> TicketDetail | None:
    ticket = db.get(Ticket, ticket_id)
    return to_detail(db, ticket) if ticket else None


def staff_queue(
    db: Session, status: str | None, department: str | None, limit: int = 100
) -> Sequence[Ticket]:
    """Most urgent first, then whoever has waited longest."""
    urgency = case({"high": 0, "medium": 1, "low": 2}, value=Ticket.priority, else_=3)
    query = select(Ticket).order_by(urgency, Ticket.id).limit(limit)
    if status:
        query = query.where(Ticket.status == status)
    if department:
        query = query.where(Ticket.department == department)
    return db.scalars(query).all()


def reply_to_ticket(db: Session, ticket_id: int, reply: str) -> TicketDetail | None:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        return None
    ticket.staff_reply = reply
    ticket.status = "resolved"
    db.commit()
    return to_detail(db, ticket)


def to_detail(db: Session, ticket: Ticket) -> TicketDetail:
    """Combine a ticket with the details of its latest run."""
    detail = TicketDetail.model_validate(ticket)
    run = db.scalar(
        select(AgentRun)
        .where(AgentRun.ticket_id == ticket.id)
        .order_by(AgentRun.id.desc())
        .limit(1)
    )
    if run is None or run.execution_status == "error":
        return detail
    tool = ToolResult.model_validate(run.tool_result) if run.tool_result else None
    return detail.model_copy(
        update={"triage_source": run.triage_source, "sources": run.sources, "tool_result": tool}
    )
