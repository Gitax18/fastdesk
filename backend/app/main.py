from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, staff, tickets
from app.config import settings
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine
from app.rag.ingest import ingest_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(engine)
    if settings.auto_ingest:
        with SessionLocal() as db:
            ingest_if_empty(db)
    yield


app = FastAPI(title="FastDesk", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(health.router)
app.include_router(tickets.router)
app.include_router(staff.router)
