from collections.abc import Sequence

from sqlalchemy import case, select
from sqlalchemy.orm import Session

from app.db.models import AgentRun, Ticket
from app.departments.base import run_handler
from app.departments.registry import DEPARTMENTS
from app.schemas.ticket import TicketCreate, TicketDetail
from app.schemas.tool import ToolResult
from app.triage.classifier import classify
from app.triage.rules import decide_route

ESCALATE_MESSAGE = (
    "This ticket looks sensitive, so it needs a person to review it. "
    "Please contact your security or HR team directly if it is urgent."
)
CLARIFY_MESSAGE = "Could you tell us a bit more about what you need and which team it is for?"


def process_ticket(db: Session, payload: TicketCreate) -> TicketDetail:
    ticket = Ticket(title=payload.title, description=payload.description, status="open")
    db.add(ticket)
    db.commit()  # keep the ticket even if triage fails

    triage, source = classify(ticket.title, ticket.description)
    route = decide_route(triage, f"{ticket.title} {ticket.description}")

    ticket.department = triage.department
    ticket.category = triage.category
    ticket.confidence = triage.confidence
    ticket.priority = triage.priority
    run = AgentRun(
        ticket_id=ticket.id,
        department=triage.department,
        triage_source=source,
        sources=[],
        execution_status="ok",
    )
    if route == "escalate":
        ticket.priority = "high"
        ticket.status = "needs_human"
        ticket.response = ESCALATE_MESSAGE
    elif route == "clarify":
        ticket.status = "needs_human"
        ticket.response = triage.clarification_question or CLARIFY_MESSAGE
    else:
        result = run_handler(db, DEPARTMENTS[route], ticket.title, ticket.description, triage)
        ticket.status = result.status
        ticket.response = result.response
        run.sources = result.sources
        if result.tool_result:
            run.tool_name = result.tool_result.tool
            run.tool_result = result.tool_result.model_dump()

    db.add(run)
    db.commit()
    return to_detail(db, ticket)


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
    if run is None:
        return detail
    tool = ToolResult.model_validate(run.tool_result) if run.tool_result else None
    return detail.model_copy(
        update={"triage_source": run.triage_source, "sources": run.sources, "tool_result": tool}
    )
