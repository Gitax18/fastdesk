import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.config import settings
from app.db.init_db import init_db
from app.db.models import Base
from app.db.session import get_db
from app.main import app

TEST_DB = "fastdesk_test"


@pytest.fixture(autouse=True)
def no_api_key(monkeypatch):
    """Never call the real Jev API from tests."""
    monkeypatch.setattr(settings, "typesafe_api_key", SecretStr(""))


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
def client(test_engine):
    """Roll back everything a test writes, including service commits."""
    with test_engine.connect() as conn:
        outer = conn.begin()
        with Session(conn, join_transaction_mode="create_savepoint") as db:
            app.dependency_overrides[get_db] = lambda: db
            yield TestClient(app)
            app.dependency_overrides.clear()
        outer.rollback()
