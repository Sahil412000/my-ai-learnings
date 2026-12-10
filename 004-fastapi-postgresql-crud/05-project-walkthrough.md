# 5. Project Walkthrough: Tasks API

Part of [FastAPI + PostgreSQL CRUD](resource.md). Project: [tasks-api/](tasks-api/). How to run it: [tasks-api/README.md](tasks-api/README.md).

This note follows the code file by file, then traces one request from curl to PostgreSQL and back.

## The layers

```text
HTTP request
   │
   ▼
main.py      routes: URL + method → function. Validates input, returns status codes.
   │           uses schemas.py (Pydantic) for request/response shapes
   ▼
crud.py      database operations: create, list, get, update, delete
   │           uses models.py (SQLAlchemy) for the table
   ▼
database.py  engine (connection pool) and one session per request
   │           uses config.py for DATABASE_URL from .env
   ▼
PostgreSQL
```

Each layer only talks to the one below. That's why you could swap PostgreSQL for SQLite by changing one line in `.env`, or add a command-line tool that reuses `crud.py` without any HTTP.

## File by file

### [config.py](tasks-api/app/config.py): settings

Loads `.env` and exposes `DATABASE_URL` and `SQL_ECHO`. The same `.env` + `os.getenv` pattern as [003 note 1](../003-python-for-ai-development/01-environment-setup.md). The path is built from `__file__`, so it works whichever folder you run from.

### [database.py](tasks-api/app/database.py): the connection

- `engine`: created once; holds the connection pool.
- `SessionLocal`: makes sessions.
- `Base`: every model inherits from it, so `Base.metadata` knows all the tables.
- `get_db()`: a generator dependency. FastAPI runs the code up to `yield` before the endpoint, then the `finally` after the response, so every session is closed.

### [models.py](tasks-api/app/models.py): the table

The `Task` class **is** the `tasks` table. The docstring at the top shows the `CREATE TABLE` it produces. Note the two kinds of default:
- `default=False` → Python fills it in.
- `server_default=func.now()` → PostgreSQL fills it in.

### [schemas.py](tasks-api/app/schemas.py): the API's shapes

Three Pydantic models, because each direction needs different fields:

| Schema | Used for | Has id/timestamps? | Fields required? |
|---|---|---|---|
| `TaskCreate` | POST body | no (the database sets them) | `title` required |
| `TaskUpdate` | PATCH body | no | all optional |
| `TaskRead` | every response | yes | all present |

**Why not use the SQLAlchemy model for everything?** A client could then send `"id": 99` or `"created_at"` and overwrite them, and any column you add later (say `owner_password`) would automatically appear in responses. Separate schemas make the API contract explicit.

`TaskUpdate`'s `not_null` validator rejects `{"title": null}`: the column is `NOT NULL`, and without this check the database would reject it with a 500 error instead of a clear 422.

`TaskRead` has `from_attributes=True` so Pydantic can read `task.title` from an ORM object.

### [crud.py](tasks-api/app/crud.py): the database operations

One function per operation, each with the SQL it produces in its docstring. They take a session and plain data and return model objects, with no FastAPI imports, so they're easy to test or reuse.

The key line in `update_task`:

```python
data.model_dump(exclude_unset=True)
```

A PATCH of `{"done": true}` gives `{"done": True}`, not `{"title": None, "description": None, "done": True}`. So only `done` changes. That's what makes it a partial update.

### [main.py](tasks-api/app/main.py): the routes

- `lifespan`: runs `create_all` at startup.
- `get_task_or_404`: a dependency reused by GET/PATCH/DELETE on `/tasks/{task_id}`.
- Five CRUD routes and `/health`. Each is a few lines: validate (automatic), call `crud`, return.

## Tracing one request: PATCH /tasks/1

```bash
curl -X PATCH http://127.0.0.1:8000/tasks/1 -H "Content-Type: application/json" -d '{"done": true}'
```

1. **uvicorn** receives the HTTP request and passes it to FastAPI.
2. FastAPI matches `PATCH /tasks/{task_id}` → `update_task` in main.py.
3. It resolves the parameters:
   - `data: TaskUpdate` ← validates the JSON body. Invalid → 422, the function never runs.
   - `task: Task = Depends(get_task_or_404)` ← needs `task_id` (from the path, converted to int) and `db` (from `get_db`, which opens a session).
   - `get_task_or_404` runs `crud.get_task` → `SELECT ... WHERE id = 1`. Missing → 404.
   - `db: Session = Depends(get_db)` ← the **same** session (dependencies are cached per request).
4. `crud.update_task` sets `task.done = True` and commits → `UPDATE tasks SET done=true, updated_at=now() WHERE id = 1`.
5. `db.refresh(task)` reloads the row (new `updated_at`).
6. FastAPI converts the returned `Task` with `TaskRead` → JSON, status 200.
7. `get_db`'s `finally` closes the session.

With `SQL_ECHO=true`, you'll see the `SELECT` and `UPDATE` in the uvicorn terminal in that order.

## Things to try

Make one change at a time, restart if needed, and test in `/docs`.

1. **Watch the SQL.** Call each endpoint and match the SQL in the terminal to the `crud.py` docstrings.
2. **Break validation.** Send `{"title": 123}`, `{"title": "x" * 300}`, `{}`, and `/tasks?limit=0`. Read the 422 messages.
3. **Search.** Add a `q: Optional[str] = None` query parameter to `list_tasks` and filter with `Task.title.ilike(f"%{q}%")` in crud.py.
4. **Count.** Add `GET /tasks/count` returning `{"total": ..., "done": ...}`. Declare it **above** `/tasks/{task_id}` in main.py (see the route-order mistake in [note 2](02-fastapi-basics.md#common-mistakes)).
5. **New column.** Add `priority: Mapped[int] = mapped_column(default=3)` to the model, `priority` to the three schemas (with `Field(ge=1, le=5)`), then `DROP TABLE tasks;` in psql and restart.
6. **Sort.** Add an `order_by` query parameter that accepts `"created_at"` or `"title"` (use `Literal`).
7. **Second resource.** Add `projects` with a one-to-many relationship to tasks ([note 4](04-sqlalchemy-orm.md#relationships-preview)) and `GET /projects/{id}/tasks`.

## Where this leads for AI apps

The same structure serves an LLM app:

| This project | An AI app |
|---|---|
| `POST /tasks` | `POST /chat` that calls an LLM and returns its reply |
| `tasks` table | `conversations` and `messages` tables storing chat history |
| `TaskCreate` schema | the request shape, e.g. `{"conversation_id": 1, "message": "..."}` |
| `crud.py` | functions to save messages and load history for the next LLM call |
| `lifespan` | create the LLM client or load an embedding model once |
| `description TEXT` | `embedding vector(1536)` with pgvector, for RAG |

Since the LLM API is stateless ([002](../002-llm-fundamentals/calling-llm-apis/conversations-and-usage.md)), a database like this is where chat history actually lives in a real product.
