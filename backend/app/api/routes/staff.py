from fastapi import APIRouter, Depends, HTTPException

from app.db.session import DbSession
from app.schemas.staff import StaffLogin, StaffReply, StaffSession
from app.schemas.ticket import Status, TicketDetail, TicketListItem
from app.schemas.triage import Department
from app.services import staff_auth
from app.services import tickets as service

router = APIRouter(prefix="/staff", tags=["staff"])
protected = [Depends(staff_auth.require_staff)]


@router.post("/login", response_model=StaffSession)
def login(payload: StaffLogin):
    return StaffSession(token=staff_auth.sign_in(payload.password))


@router.post("/logout")
def logout(token: staff_auth.StaffToken) -> dict[str, str]:
    staff_auth.sessions.pop(token, None)
    return {"status": "signed out"}


@router.get("/tickets", response_model=list[TicketListItem], dependencies=protected)
def staff_tickets(
    db: DbSession, status: Status | None = None, department: Department | None = None
):
    return service.staff_queue(db, status, department)


@router.post("/tickets/{ticket_id}/reply", response_model=TicketDetail, dependencies=protected)
def reply(ticket_id: int, payload: StaffReply, db: DbSession):
    ticket = service.reply_to_ticket(db, ticket_id, payload.reply)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
