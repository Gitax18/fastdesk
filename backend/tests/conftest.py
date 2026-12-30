import hashlib
import os

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

os.environ["LANGSMITH_TRACING"] = "false"  # never send traces from tests

from app.config import settings
from app.db.init_db import init_db
from app.db.models import Base
from app.db.session import get_db
from app.main import app
from app.rag import embeddings

TEST_DB = "fastdesk_test"


@pytest.fixture(autouse=True)
def no_api_keys(monkeypatch):
    """Never call the real Jev or Grok APIs from tests."""
    monkeypatch.setattr(settings, "typesafe_api_key", SecretStr(""))
    monkeypatch.setattr(settings, "xai_api_key", SecretStr(""))
    monkeypatch.setattr(settings, "staff_password", SecretStr(""))


def fake_embed(text: str) -> list[float]:
    """Count words into 384 buckets, so texts that share words get similar vectors."""
    vector = [0.0] * 384
    for word in text.lower().split():
        vector[int(hashlib.sha256(word.encode()).hexdigest(), 16) % 384] += 1
    return vector


@pytest.fixture(autouse=True)
def fake_embeddings(monkeypatch):
    """Never load the real embedding model in tests."""
    monkeypatch.setattr(embeddings, "embed_query", fake_embed)
    monkeypatch.setattr(embeddings, "embed_passages", lambda texts: [fake_embed(t) for t in texts])


@pytest.fixture(scope="session")
def test_engine():
    """Use a separate database so tests never touch development tickets."""
    url = make_url(settings.database_url)
    args = {"connect_timeout": 3}
    admin = create_engine(url, isolation_level="AUTOCOMMIT", connect_args=args)
    try:
        with admin.connect() as conn:
            query = text("SELECT 1 FROM pg_database WHERE datname = :name")
            if not conn.scalar(query, {"name": TEST_DB}):
                conn.execute(text(f"CREATE DATABASE {TEST_DB}"))
    except OperationalError:
        pytest.skip("Postgres is not reachable")
    finally:
        admin.dispose()

    engine = create_engine(url.set(database=TEST_DB), connect_args=args)
    Base.metadata.drop_all(engine)  # clear anything an interrupted run left behind
    init_db(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db(test_engine):
    """Roll back everything a test writes, including service commits."""
    with test_engine.connect() as conn:
        outer = conn.begin()
        with Session(conn, join_transaction_mode="create_savepoint") as session:
            yield session
        outer.rollback()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
