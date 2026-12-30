from sqlalchemy import Engine, text

from app.db.models import Base


def init_db(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        Base.metadata.create_all(conn)
        # create_all never changes existing tables, so add newer columns here.
        conn.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS staff_reply TEXT"))
