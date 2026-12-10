# 2. FastAPI Basics

Part of [FastAPI + PostgreSQL CRUD](resource.md). Project file: [tasks-api/app/main.py](tasks-api/app/main.py)

FastAPI is a Python framework for building APIs. You write normal functions with type hints; FastAPI turns them into HTTP endpoints, validates input with Pydantic, converts output to JSON and generates interactive docs.

## Hello world

```python
# hello.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello"}
```

```bash
pip install fastapi "uvicorn[standard]"
uvicorn hello:app --reload
```

- `uvicorn` is the **server** that listens for HTTP requests and hands them to FastAPI.
- `hello:app` means "the `app` variable in `hello.py`". For our project it's `app.main:app` (the `app` variable in `app/main.py`).
- `--reload` restarts the server when you save a file. Development only.

Open http://127.0.0.1:8000 → `{"message": "Hello"}`.

## Automatic docs

| URL | What |
|---|---|
| `/docs` | Swagger UI: every endpoint, with a **Try it out** button |
| `/redoc` | the same docs, read-only layout |
| `/openapi.json` | the machine-readable API description |

You'll use `/docs` constantly to test endpoints without writing curl commands.

## Routes

The decorator ([003 note 12](../003-python-for-ai-development/12-decorators-and-functools.md)) says which method and path the function handles:

```python
@app.get("/tasks")          # read
@app.post("/tasks")         # create
@app.patch("/tasks/{id}")   # partial update
@app.put("/tasks/{id}")     # full replace
@app.delete("/tasks/{id}")  # delete
```

Whatever the function returns (dict, list, Pydantic model, ORM object with a `response_model`) becomes the JSON response.

## Getting data from the request

FastAPI decides where each function parameter comes from by looking at it:

| Parameter looks like | Comes from | Example |
|---|---|---|
| name appears in the path `{...}` | **path** | `/tasks/{task_id}` → `task_id: int` |
| simple type (int, str, bool), not in the path | **query string** | `?done=true` → `done: bool` |
| a Pydantic model | **JSON body** | `data: TaskCreate` |
| `Depends(...)` | a **dependency** | `db: Session = Depends(get_db)` |

### Path parameters

```python
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    return {"id": task_id}
```

`/tasks/5` → `task_id = 5` (an int). `/tasks/abc` → automatic **422** error: "Input should be a valid integer". You never wrote that check.

### Query parameters

```python
from typing import Optional
from fastapi import Query

@app.get("/tasks")
def list_tasks(
    skip: int = 0,                                  # optional, default 0
    limit: int = Query(20, ge=1, le=100),           # with validation: 1..100
    done: Optional[bool] = None,                    # optional filter
):
    ...
```

`/tasks?limit=5&done=false`. `/tasks?limit=500` → 422 because of `le=100`. Booleans accept `true/false`, `1/0`, `yes/no`.

### Request body

```python
from pydantic import BaseModel, Field

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    done: bool = False

@app.post("/tasks", status_code=201)
def create_task(data: TaskCreate):
    data.title          # already validated
    data.model_dump()   # as a dict
```

Missing `title`, wrong types or an empty string → **422** with a message saying exactly which field failed. This is the same Pydantic from [003 note 8](../003-python-for-ai-development/08-classes-dataclasses-pydantic.md).

## Responses

### response_model: control what goes out

```python
@app.get("/tasks/{task_id}", response_model=TaskRead)
def get_task(...):
    return task          # a SQLAlchemy object
```

`response_model` makes FastAPI:
- convert the object to JSON using the `TaskRead` schema (needs `from_attributes=True` in the schema to read ORM objects),
- **drop any field not in the schema** (so a `password_hash` column would never leak),
- document the response shape in `/docs`.

For lists: `response_model=List[TaskRead]`.

### Status codes

```python
from fastapi import status

@app.post("/tasks", status_code=status.HTTP_201_CREATED)
@app.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
```

`status.HTTP_404_NOT_FOUND` is just the number 404 with a readable name.

### Errors: HTTPException

```python
from fastapi import HTTPException

if task is None:
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
```

Raising stops the function; the client gets `404` and `{"detail": "Task 5 not found"}`.

## Dependencies: Depends

A dependency is a function FastAPI runs **before** your endpoint, passing its result in. Use it for anything several endpoints need: a database session, the current user, settings.

```python
def get_db():
    db = SessionLocal()
    try:
        yield db          # the endpoint runs here, using db
    finally:
        db.close()        # runs after the response, even if there was an error

@app.get("/tasks")
def list_tasks(db: Session = Depends(get_db)):
    ...
```

With `yield`, code before it is setup and code after it is cleanup: every request gets its own session, and it's always closed.

Dependencies can use other dependencies. Our project's `get_task_or_404` uses `get_db` and the path's `task_id`, and either returns the task or raises 404:

```python
def get_task_or_404(task_id: int, db: Session = Depends(get_db)) -> Task:
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task

@app.get("/tasks/{task_id}", response_model=TaskRead)
def get_task(task: Task = Depends(get_task_or_404)):
    return task
```

Three endpoints (get, update, delete) reuse it, so the 404 logic exists once.

Within one request, FastAPI runs each dependency **once** and shares the result. So when both `get_task_or_404` and the endpoint ask for `get_db`, they get the same session.

## Startup and shutdown: lifespan

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    print("startup: connect, create tables, load models...")
    yield
    print("shutdown: close connections")

app = FastAPI(lifespan=lifespan)
```

In AI apps this is where you load an embedding model or create the LLM client once, instead of on every request.

## def vs async def

```python
@app.get("/a")
def a(): ...          # FastAPI runs it in a thread pool: fine for blocking code

@app.get("/b")
async def b(): ...    # runs on the event loop: only use with awaitable code
```

- Using a **sync** library (SQLAlchemy sync session, `requests`, the sync OpenAI client)? Use `def`. Our project does this.
- Using **async** libraries (`httpx.AsyncClient`, `AsyncOpenAI`, async SQLAlchemy)? Use `async def` and `await` ([003 note 13](../003-python-for-ai-development/13-async-await.md)).
- Never call blocking code inside `async def`: it freezes every other request.

## Organising bigger apps: APIRouter

Our project keeps routes in `main.py`. As apps grow, split them:

```python
# app/routers/tasks.py
from fastapi import APIRouter
router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("")
def list_tasks(): ...

# app/main.py
from app.routers import tasks
app.include_router(tasks.router)
```

## Common mistakes

- Running `uvicorn main:app` from the wrong folder → "Could not import module". Run from `tasks-api/` with `app.main:app`.
- Returning an ORM object without a `response_model` (or without `from_attributes=True`) → serialisation errors.
- Forgetting `-H "Content-Type: application/json"` in curl → 422.
- Two routes where one shadows the other: `/tasks/{task_id}` declared before `/tasks/stats` catches "stats" as an id. Declare fixed paths first.
