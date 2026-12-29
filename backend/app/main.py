from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import health
from app.db.init_db import init_db
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(engine)
    yield


app = FastAPI(title="FastDesk", lifespan=lifespan)
app.include_router(health.router)
