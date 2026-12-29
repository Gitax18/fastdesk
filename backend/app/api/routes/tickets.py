from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.db.session import DbSession
from app.schemas.ticket import TicketCreate, TicketDetail, TicketListItem
from app.services import tickets as service

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", status_code=201, response_model=TicketDetail)
def create_ticket(payload: TicketCreate, db: DbSession):
    return service.process_ticket(db, payload)


@router.get("", response_model=list[TicketListItem])
def list_tickets(db: DbSession, limit: Annotated[int, Query(ge=1, le=100)] = 50):
    return service.list_tickets(db, limit)


@router.get("/{ticket_id}", response_model=TicketDetail)
def get_ticket(ticket_id: int, db: DbSession):
    ticket = service.get_ticket(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
