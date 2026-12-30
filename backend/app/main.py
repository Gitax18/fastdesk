import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import health, staff, tickets
from app.config import settings
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine
from app.rag.ingest import ingest_if_changed
from app.services.tickets import release_stuck_tickets

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)  # it logs every request at INFO
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(engine)
    with SessionLocal() as db:
        release_stuck_tickets(db)
        if settings.auto_ingest:
            ingest_if_changed(db)
    yield


app = FastAPI(title="FastDesk", lifespan=lifespan)


@app.middleware("http")
async def errors_as_json(request: Request, call_next):
    """Runs inside the CORS middleware, so the web page can read the message."""
    try:
        return await call_next(request)
    except Exception:
        logger.exception("%s %s failed", request.method, request.url.path)
        return JSONResponse({"detail": "Something went wrong on our side. Try again."}, 500)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(health.router)
app.include_router(tickets.router)
app.include_router(staff.router)
