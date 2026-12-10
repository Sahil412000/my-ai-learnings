"""The FastAPI app: routes (URL + HTTP method) that call the CRUD functions.

Run from the tasks-api folder:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import crud
from app.database import Base, engine, get_db
from app.models import Task
from app.schemas import TaskCreate, TaskRead, TaskUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create any tables that don't exist yet.
    # (Real projects use migrations, e.g. Alembic, instead. See the notes.)
    Base.metadata.create_all(bind=engine)
    yield
    # Code here would run once at shutdown.
    engine.dispose()


app = FastAPI(
    title="Tasks API",
    description="A simple CRUD API with FastAPI and PostgreSQL.",
    version="1.0.0",
    lifespan=lifespan,
)


# A reusable dependency: loads the task from the {task_id} in the URL, or returns 404.
# Any endpoint that declares `task: Task = Depends(get_task_or_404)` gets this for free.
def get_task_or_404(task_id: int, db: Session = Depends(get_db)) -> Task:
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {task_id} not found")
    return task


@app.get("/health", tags=["health"])
def health(db: Session = Depends(get_db)):
    """Check that the API is up and can reach the database."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}


# ---------- Create ----------
@app.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(data: TaskCreate, db: Session = Depends(get_db)):
    """Create a task. FastAPI validates the JSON body against TaskCreate (422 if invalid)."""
    return crud.create_task(db, data)


# ---------- Read (many) ----------
@app.get("/tasks", response_model=List[TaskRead], tags=["tasks"])
def list_tasks(
    skip: int = Query(0, ge=0, description="How many tasks to skip (for paging)"),
    limit: int = Query(20, ge=1, le=100, description="Maximum tasks to return"),
    done: Optional[bool] = Query(None, description="Filter by done / not done"),
    db: Session = Depends(get_db),
):
    """List tasks. Query parameters come from the URL: /tasks?done=false&limit=5"""
    return crud.list_tasks(db, skip=skip, limit=limit, done=done)


# ---------- Read (one) ----------
@app.get("/tasks/{task_id}", response_model=TaskRead, tags=["tasks"])
def get_task(task: Task = Depends(get_task_or_404)):
    """Get one task by id. {task_id} in the path is converted to an int (422 if it isn't one)."""
    return task


# ---------- Update ----------
@app.patch("/tasks/{task_id}", response_model=TaskRead, tags=["tasks"])
def update_task(data: TaskUpdate, task: Task = Depends(get_task_or_404), db: Session = Depends(get_db)):
    """Partly update a task: send only the fields you want to change."""
    return crud.update_task(db, task, data)


# ---------- Delete ----------
@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task: Task = Depends(get_task_or_404), db: Session = Depends(get_db)):
    """Delete a task. 204 means success with no response body."""
    crud.delete_task(db, task)
