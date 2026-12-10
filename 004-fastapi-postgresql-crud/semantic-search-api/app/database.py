"""Engine, SessionLocal, Base, get_db (same pattern as tasks-api)."""

from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL, SQL_ECHO

# One engine for the whole app: it keeps a pool of connections to Supabase.
# pool_pre_ping checks a connection is still alive before using it; hosted
# databases close idle connections, and this avoids "connection closed" errors.
engine = create_engine(DATABASE_URL, echo=SQL_ECHO, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Every table model inherits from this."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, always closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
