"""The documents table.

The Document class below creates this table:

    CREATE TABLE documents (
        id         SERIAL PRIMARY KEY,
        content    TEXT NOT NULL,
        embedding  VECTOR(1536) NOT NULL,
        model      VARCHAR(100) NOT NULL,
        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
    );
"""

from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config import EMBEDDING_DIM
from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(Text)

    # The pgvector column. Vector(1536) -> VECTOR(1536) in Postgres.
    # The size comes from config so the model, the column and the length check
    # in embeddings.py can never disagree. In Python it's a list of floats.
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIM))

    # Which embedding model produced the vector. Vectors from different models
    # can't be compared, so it's worth knowing (see 06-pgvector.md, tips).
    model: Mapped[str] = mapped_column(String(100))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"Document(id={self.id}, content={self.content[:40]!r})"
