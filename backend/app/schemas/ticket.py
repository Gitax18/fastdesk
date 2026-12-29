from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.schemas.triage import TriageSource

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]
Description = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=10, max_length=4000)
]


class TicketCreate(BaseModel):
    title: Title
    description: Description


class TicketListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    department: str | None
    priority: str | None
    status: str
    created_at: datetime


class TicketDetail(TicketListItem):
    description: str
    category: str | None
    confidence: float | None
    response: str | None
    triage_source: TriageSource | None = None
    updated_at: datetime
