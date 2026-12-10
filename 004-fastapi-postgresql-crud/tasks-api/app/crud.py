"""CRUD functions: all database reads and writes for tasks live here.

The endpoints in main.py don't touch SQL or the session details directly.
They call these functions, which keeps the HTTP layer and the database layer separate.
"""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate, TaskUpdate


def create_task(db: Session, data: TaskCreate) -> Task:
    """INSERT INTO tasks (...) VALUES (...) RETURNING ..."""
    task = Task(**data.model_dump())  # {"title": ..., "description": ..., "done": ...}
    db.add(task)       # stage the new row
    db.commit()        # save it: PostgreSQL assigns id and created_at
    db.refresh(task)   # reload the row so task.id and the timestamps are filled in
    return task


def list_tasks(db: Session, skip: int = 0, limit: int = 20, done: Optional[bool] = None) -> List[Task]:
    """SELECT * FROM tasks [WHERE done = ...] ORDER BY id LIMIT ... OFFSET ..."""
    stmt = select(Task)
    if done is not None:
        stmt = stmt.where(Task.done == done)
    stmt = stmt.order_by(Task.id).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def get_task(db: Session, task_id: int) -> Optional[Task]:
    """SELECT * FROM tasks WHERE id = ... -> the Task, or None if it doesn't exist."""
    return db.get(Task, task_id)


def update_task(db: Session, task: Task, data: TaskUpdate) -> Task:
    """UPDATE tasks SET <only the fields the client sent> WHERE id = ..."""
    # exclude_unset=True: only fields present in the request body, so a PATCH
    # with {"done": true} doesn't wipe the title or description.
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)  # same as task.done = True, for any field name
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    """DELETE FROM tasks WHERE id = ..."""
    db.delete(task)
    db.commit()
