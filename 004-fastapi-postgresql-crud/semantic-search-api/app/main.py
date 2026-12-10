"""FastAPI app.

TODO (step 7): POST /documents, GET /documents, GET /health
TODO (step 9): POST /search
TODO (step 11): turn embedding API errors into 502/503
Run: uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app import models  # noqa: F401  (importing registers Document on Base.metadata)
from app.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Make sure pgvector is enabled. create_all can create tables but not
    #    extensions, and the VECTOR type doesn't exist until the extension does.
    #    IF NOT EXISTS makes this a no-op when it's already on (as in Supabase).
    with engine.begin() as conn:  # begin() = a transaction that commits on exit
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

    # 2. Create any tables that don't exist yet (here: documents).
    Base.metadata.create_all(bind=engine)

    yield
    engine.dispose()


app = FastAPI(
    title="Semantic Search API",
    description="Store text with its embedding and find the most similar texts.",
    version="0.1.0",
    lifespan=lifespan,
)
