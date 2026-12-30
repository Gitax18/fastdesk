"""One shared staff password. Sessions are kept in memory, so a restart signs everyone out."""

import secrets
import time
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

SESSION_SECONDS = 8 * 60 * 60
MAX_FAILURES = 5  # wrong passwords allowed per minute, to slow down guessing

sessions: dict[str, float] = {}  # token -> expiry time
failures: list[float] = []


def sign_in(password: str) -> str:
    now = time.time()
    expected = settings.staff_password.get_secret_value()
    if not expected:
        raise HTTPException(503, "The staff dashboard is off. Set STAFF_PASSWORD in .env.")
    failures[:] = [t for t in failures if t > now - 60]
    if len(failures) >= MAX_FAILURES:
        raise HTTPException(429, "Too many wrong passwords. Wait a minute, then try again.")
    if not secrets.compare_digest(password.encode(), expected.encode()):
        failures.append(now)
        raise HTTPException(401, "Wrong password.")
    token = secrets.token_urlsafe(32)
    sessions[token] = now + SESSION_SECONDS
    return token


def require_staff(
    header: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))],
) -> str:
    """Allow the request only with a current token, and return that token."""
    token = header.credentials if header else ""
    if sessions.get(token, 0) < time.time():
        sessions.pop(token, None)
        raise HTTPException(401, "Please sign in.")
    return token


StaffToken = Annotated[str, Depends(require_staff)]
