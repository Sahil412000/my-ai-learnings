"""Database connection: the engine, sessions, and the base class for models."""

from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL, SQL_ECHO

# The engine manages a pool of connections to PostgreSQL. Create it once per app.
engine = create_engine(DATABASE_URL, echo=SQL_ECHO)

# A factory that makes Session objects. A session is one "conversation" with the
# database: you add/change objects on it, then commit to save them.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Every table model inherits from this, so SQLAlchemy knows about it."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, always closed afterwards.

    Code before `yield` runs before the endpoint; code after it (the finally)
    runs once the response is sent, even if the endpoint raised an error.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
