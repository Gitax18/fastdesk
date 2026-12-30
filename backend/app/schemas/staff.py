from typing import Annotated

from pydantic import BaseModel, StringConstraints


class StaffLogin(BaseModel):
    password: str


class StaffSession(BaseModel):
    token: str


class StaffReply(BaseModel):
    reply: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=4000)]
