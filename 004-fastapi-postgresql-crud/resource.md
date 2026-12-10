# FastAPI + PostgreSQL CRUD

Build a REST API that creates, reads, updates and deletes data in PostgreSQL. The notes cover the basics of each piece; the project puts them together in about 200 lines you can run and change.

Builds on [Python for AI Development](../003-python-for-ai-development/resource.md), especially Pydantic (note 8), type hints (note 9), decorators (note 12) and async (note 13).

## Stack

| Piece | Role |
|---|---|
| **FastAPI** | web framework: routes, validation, docs |
| **Uvicorn** | the server that runs the FastAPI app |
| **Pydantic** | request and response shapes |
| **SQLAlchemy 2.0** | Python ↔ database (ORM) |
| **psycopg 3** | the PostgreSQL driver SQLAlchemy uses |
| **PostgreSQL** | the database (run with Docker, Postgres.app or a free hosted service) |

## Notes

1. [HTTP and REST basics](01-http-and-rest-basics.md): requests, methods, status codes, CRUD ↔ HTTP, curl
2. [FastAPI basics](02-fastapi-basics.md): routes, path/query/body parameters, `response_model`, `HTTPException`, `Depends`, lifespan, `def` vs `async def`
3. [PostgreSQL basics](03-postgresql-basics.md): tables and types, psql, SQL CRUD, constraints, JOIN, indexes, transactions, SQL injection
4. [SQLAlchemy ORM](04-sqlalchemy-orm.md): engine, session, models, CRUD with the ORM, rollback, migrations with Alembic
5. [Project walkthrough](05-project-walkthrough.md): every file explained, one request traced end to end, exercises
6. [pgvector](06-pgvector.md): the `vector` type, distance operators, top-k queries, HNSW vs IVFFlat indexes, using it from SQLAlchemy
7. [Milestone 1: semantic search API](07-milestone-1-semantic-search.md): a step-by-step practice guide (no solution) to build a FastAPI service that embeds text, stores it in pgvector and returns the top 3 most similar records

## Project

[tasks-api/](tasks-api/): a to-do task API. Start with its [README](tasks-api/README.md) to run it.

```text
POST   /tasks             create
GET    /tasks             list (filter by done, paging)
GET    /tasks/{task_id}   read one
PATCH  /tasks/{task_id}   update some fields
DELETE /tasks/{task_id}   delete
GET    /health            API + database check
```

## Suggested order

1. Read notes 1 and 2, then run the project and play with `/docs`.
2. Read note 3 and explore the `tasks` table in psql while calling the API.
3. Read note 4 with [crud.py](tasks-api/app/crud.py) open, comparing each function to the SQL in the logs.
4. Read note 5 and do the exercises at the end.
5. Read note 6 and do its SQL exercise with 3-number vectors in the Supabase SQL Editor.
6. Build Milestone 1 (note 7) on your own, using tasks-api as your structural reference.
