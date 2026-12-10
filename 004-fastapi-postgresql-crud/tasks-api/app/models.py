"""Database models: Python classes that map to PostgreSQL tables.

The Task class below creates this table:

    CREATE TABLE tasks (
        id          SERIAL PRIMARY KEY,
        title       VARCHAR(200) NOT NULL,
        description TEXT,
        done        BOOLEAN NOT NULL DEFAULT false,
        created_at  TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        updated_at  TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
    );
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    # Mapped[int] -> NOT NULL column. Mapped[Optional[str]] -> column that allows NULL.
    id: Mapped[int] = mapped_column(primary_key=True)  # auto-incrementing 1, 2, 3...
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text)
    done: Mapped[bool] = mapped_column(default=False, server_default="false")

    # server_default=func.now(): PostgreSQL fills in the time when the row is inserted.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # onupdate=func.now(): SQLAlchemy sets it again on every UPDATE.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self.title!r}, done={self.done})"
