# 4. SQLAlchemy: Python Talking to PostgreSQL

Part of [FastAPI + PostgreSQL CRUD](resource.md). Project files: [database.py](tasks-api/app/database.py), [models.py](tasks-api/app/models.py), [crud.py](tasks-api/app/crud.py)

SQLAlchemy is the standard Python library for SQL databases. Its **ORM** (Object-Relational Mapper) lets you work with rows as Python objects: `task.done = True` instead of writing `UPDATE` statements. It writes the SQL for you, safely.

```text
FastAPI endpoint  ->  crud.py (SQLAlchemy ORM)  ->  psycopg (driver)  ->  PostgreSQL
```

This note covers SQLAlchemy **2.0** style. Older tutorials use `db.query(Task)...`; that still works but is the legacy style.

## The three pieces

### 1. Engine: the connection to the database

```python
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg://tasks_user:tasks_password@localhost:5432/tasks_db",
    echo=True,                  # print every SQL statement: great for learning
)
```

Create it **once** for the whole app. It keeps a **pool** of open connections and reuses them, because opening a database connection is slow.

### 2. Session: one unit of work

```python
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

db = SessionLocal()     # borrow a connection
...                     # add, change, delete objects
db.commit()             # save everything as one transaction
db.close()              # give the connection back
```

A session tracks the objects you've loaded or added, and turns your changes into SQL when you commit. In FastAPI, each request gets its own session through the `get_db` dependency ([note 2](02-fastapi-basics.md)).

`expire_on_commit=False` keeps objects readable after `commit()` without another database trip.

### 3. Models: classes that map to tables

```python
from typing import Optional
from sqlalchemy import String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text)
    done: Mapped[bool] = mapped_column(default=False)
```

- `Mapped[int]` → `NOT NULL` column. `Mapped[Optional[str]]` → nullable column.
- `mapped_column(...)` adds details: type length, primary key, defaults, `unique=True`, `index=True`.
- `default=` is set by Python; `server_default=` is set by PostgreSQL (shows up in `CREATE TABLE`).

### Creating the tables

```python
Base.metadata.create_all(bind=engine)
```

Runs `CREATE TABLE` for every model whose table doesn't exist yet. Our project calls it at startup.

It **never changes existing tables**. Add a column to the model and `create_all` does nothing. That's what migrations are for (below).

## CRUD with the ORM

| Operation | ORM code | SQL it sends |
|---|---|---|
| Create | `db.add(Task(title="x")); db.commit()` | `INSERT INTO tasks ... RETURNING id` |
| Read one by id | `db.get(Task, 5)` | `SELECT ... WHERE id = 5` |
| Read many | `db.scalars(select(Task)).all()` | `SELECT ... FROM tasks` |
| Update | `task.done = True; db.commit()` | `UPDATE tasks SET done = true WHERE id = 5` |
| Delete | `db.delete(task); db.commit()` | `DELETE FROM tasks WHERE id = 5` |

### Create

```python
task = Task(title="Buy milk", description="2 litres")
db.add(task)
db.commit()
db.refresh(task)     # reload: task.id and server defaults (created_at) are now set
```

### Read

```python
from sqlalchemy import func, select

db.get(Task, 5)                                     # by primary key, or None

stmt = select(Task).where(Task.done == False).order_by(Task.created_at.desc()).limit(10)
tasks = db.scalars(stmt).all()                      # list of Task objects

db.scalars(select(Task).where(Task.title == "x")).first()   # first match or None
db.scalar(select(func.count()).select_from(Task))           # a single value
```

`select(...)` builds the query; nothing runs until `db.scalars(...)` / `db.execute(...)`.

Filters use Python operators on the columns:

```python
Task.done == True
Task.title.ilike("%milk%")
Task.id.in_([1, 2, 3])
Task.description.is_(None)
and_(Task.done == False, Task.title.ilike("%a%"))     # from sqlalchemy import and_, or_
```

### Update

```python
task = db.get(Task, 5)
task.done = True                     # just change the attribute
db.commit()                          # SQLAlchemy notices the change and sends UPDATE
```

Our project updates only the fields the client sent:

```python
for field, value in data.model_dump(exclude_unset=True).items():
    setattr(task, field, value)
db.commit()
```

`setattr(task, "done", True)` is the same as `task.done = True` when the field name is in a variable.

### Delete

```python
db.delete(task)
db.commit()
```

## Errors and rollback

If a commit fails (for example a `UNIQUE` or `NOT NULL` violation), the session is in a failed state until you roll back:

```python
from sqlalchemy.exc import IntegrityError

try:
    db.add(Task(title=None))
    db.commit()
except IntegrityError:
    db.rollback()
    raise HTTPException(status_code=409, detail="Task conflicts with an existing one")
```

## Raw SQL when you want it

```python
from sqlalchemy import text

rows = db.execute(text("SELECT id, title FROM tasks WHERE done = :done"), {"done": False}).all()
```

Use `:name` placeholders, never f-strings ([note 3](03-postgresql-basics.md#sql-injection-never-build-sql-with-f-strings)). Our `/health` endpoint uses `text("SELECT 1")`.

## Migrations with Alembic

In a real project, table changes (add a column, rename, add an index) are done with **migrations**: versioned scripts that change the database step by step, committed to git with your code.

```bash
pip install alembic
alembic init migrations
# point migrations/env.py at your Base.metadata and DATABASE_URL, then:
alembic revision --autogenerate -m "add priority to tasks"   # writes the migration from your model changes
alembic upgrade head                                          # applies it
```

For learning, `create_all` is fine. If you change `models.py` in this project, drop the table first (`DROP TABLE tasks;` in psql) and restart the app so it's recreated.

## Relationships (preview)

```python
from typing import List
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    tasks: Mapped[List["Task"]] = relationship(back_populates="project")

class Task(Base):
    ...
    project_id: Mapped[Optional[int]] = mapped_column(ForeignKey("projects.id"))
    project: Mapped[Optional["Project"]] = relationship(back_populates="tasks")

project.tasks          # list of Task objects
task.project.name      # the related Project
```

## Async SQLAlchemy

There's also an async version (`create_async_engine`, `AsyncSession`, `await db.execute(...)`) for `async def` endpoints. The sync version is simpler and plenty fast for most apps; learn it first.

## Common mistakes

- Forgetting `db.commit()`: changes vanish when the session closes.
- Not calling `db.refresh(obj)` after insert, then reading `obj.created_at` → it's missing.
- Comparing to None with `==`: use `Task.description.is_(None)`.
- Using one global session for the whole app. Use one per request.
- Expecting `create_all` to add new columns to an existing table.
