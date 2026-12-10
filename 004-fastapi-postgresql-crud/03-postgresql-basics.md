# 3. PostgreSQL Basics

Part of [FastAPI + PostgreSQL CRUD](resource.md).

PostgreSQL ("Postgres") is a relational database: data lives in **tables** of rows and columns, and you talk to it with **SQL**. It's the most common database for new apps, and with the `pgvector` extension it also stores embeddings for RAG.

## Core ideas

| Term | Meaning | In our project |
|---|---|---|
| Database | a named collection of tables | `tasks_db` |
| Table | rows of the same shape | `tasks` |
| Row | one record | one task |
| Column | one field, with a type | `title VARCHAR(200)` |
| Primary key | a column that uniquely identifies each row | `id` |
| NULL | "no value" (not the same as `""` or `0`) | a task with no description |
| Role / user | who connects, with what permissions | `tasks_user` |

## Connecting

### Connection string

```text
postgresql://tasks_user:tasks_password@localhost:5432/tasks_db
            └── user ─┘ └─ password ──┘ └ host ─┘ └port┘ └ database ┘
```

SQLAlchemy adds the driver name: `postgresql+psycopg://...` (psycopg is the Python library that speaks Postgres's protocol). 5432 is Postgres's default port.

### psql: the command-line client

```bash
psql "postgresql://tasks_user:tasks_password@localhost:5432/tasks_db"
# with Docker, no local install needed:
docker exec -it tasks-postgres psql -U tasks_user -d tasks_db
```

Commands inside psql (they start with `\`, no semicolon):

| Command | Does |
|---|---|
| `\l` | list databases |
| `\c tasks_db` | connect to a database |
| `\dt` | list tables |
| `\d tasks` | describe a table: columns, types, indexes |
| `\du` | list users/roles |
| `\x` | toggle expanded display (one column per line) |
| `\q` | quit |

SQL statements end with `;`. If psql seems stuck, you probably forgot the semicolon.

GUI options: TablePlus, DBeaver, pgAdmin, or the VS Code "PostgreSQL" extension.

## Common column types

| Type | Holds | Example |
|---|---|---|
| `INTEGER` / `BIGINT` | whole numbers | `42` |
| `SERIAL` / `IDENTITY` | auto-incrementing integer (for ids) | `1, 2, 3...` |
| `NUMERIC(10, 2)` | exact decimals (money) | `19.99` |
| `REAL` / `DOUBLE PRECISION` | approximate decimals | `0.873` |
| `VARCHAR(200)` | text up to 200 characters | `'Buy milk'` |
| `TEXT` | text of any length | long descriptions, documents |
| `BOOLEAN` | true / false | `false` |
| `TIMESTAMPTZ` | date and time with time zone | `'2026-11-26 10:30:00+00'` |
| `DATE` | a date | `'2026-11-26'` |
| `UUID` | unique id | `'a3f1...'` |
| `JSONB` | JSON, stored efficiently and searchable | `'{"tags": ["ai"]}'` |

Use `TIMESTAMPTZ` (with time zone), not `TIMESTAMP`. `JSONB` is handy in AI apps for metadata and raw LLM responses.

## SQL: the CRUD statements

Strings use **single quotes** in SQL. Keywords are usually written in capitals by convention, but SQL doesn't care.

### Create a table

```sql
CREATE TABLE tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    description TEXT,
    done        BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

This is the table our project creates (see the docstring in [models.py](tasks-api/app/models.py)).

### C: INSERT

```sql
INSERT INTO tasks (title, description) VALUES ('Buy milk', '2 litres');

INSERT INTO tasks (title) VALUES ('Learn SQL'), ('Learn FastAPI');   -- several rows

INSERT INTO tasks (title) VALUES ('Read docs') RETURNING id, created_at;   -- get generated values back
```

Columns you leave out get their `DEFAULT` (or `NULL`).

### R: SELECT

```sql
SELECT * FROM tasks;                                  -- every column, every row
SELECT id, title FROM tasks;                          -- some columns
SELECT * FROM tasks WHERE done = false;               -- filter
SELECT * FROM tasks WHERE title ILIKE '%milk%';       -- case-insensitive text search
SELECT * FROM tasks WHERE description IS NULL;        -- NULL needs IS, not =
SELECT * FROM tasks ORDER BY created_at DESC;         -- newest first
SELECT * FROM tasks ORDER BY id LIMIT 10 OFFSET 20;   -- paging: rows 21-30
SELECT count(*) FROM tasks WHERE done;                -- aggregate
SELECT done, count(*) FROM tasks GROUP BY done;       -- count per group
```

Combine conditions with `AND`, `OR`, `NOT`, `IN ('a', 'b')`, `BETWEEN`.

### U: UPDATE

```sql
UPDATE tasks SET done = true, updated_at = now() WHERE id = 1;
```

**Always** include a `WHERE`. `UPDATE tasks SET done = true;` updates every row.

### D: DELETE

```sql
DELETE FROM tasks WHERE id = 1;
```

Same warning: `DELETE FROM tasks;` empties the table.

### Change or remove a table

```sql
ALTER TABLE tasks ADD COLUMN priority INTEGER NOT NULL DEFAULT 3;
DROP TABLE tasks;           -- deletes the table and all its data
```

## Constraints: rules the database enforces

```sql
title    VARCHAR(200) NOT NULL          -- must have a value
email    TEXT UNIQUE                     -- no two rows with the same value
priority INTEGER CHECK (priority BETWEEN 1 AND 5)
user_id  INTEGER REFERENCES users(id) ON DELETE CASCADE   -- foreign key
```

Constraints protect data even if a bug in your app (or someone using psql) tries to write bad values. Validate in the API (Pydantic) **and** in the database.

## Relationships and JOIN

Tables link through **foreign keys**. A project has many tasks:

```sql
CREATE TABLE projects (id SERIAL PRIMARY KEY, name TEXT NOT NULL);
ALTER TABLE tasks ADD COLUMN project_id INTEGER REFERENCES projects(id);

SELECT tasks.title, projects.name
FROM tasks
JOIN projects ON projects.id = tasks.project_id
WHERE projects.name = 'Home';
```

`ON DELETE CASCADE` on the foreign key means deleting a project also deletes its tasks.

## Indexes

An index makes lookups on a column fast, like a book's index. Primary keys get one automatically.

```sql
CREATE INDEX idx_tasks_done ON tasks (done);
```

Add indexes on columns you filter or sort by a lot. They slow down writes slightly and use space, so don't index everything.

## Transactions

A transaction groups statements so they all succeed or none do:

```sql
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;        -- or ROLLBACK; to undo both
```

SQLAlchemy's `db.commit()` and `db.rollback()` are exactly this ([note 4](04-sqlalchemy-orm.md)).

## SQL injection: never build SQL with f-strings

```python
# DANGEROUS: a title of  '); DROP TABLE tasks; --  runs as SQL
cursor.execute(f"INSERT INTO tasks (title) VALUES ('{title}')")

# Safe: the driver sends the value separately from the SQL
cursor.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
```

SQLAlchemy always uses the safe form. You can see it in the logs: `VALUES (%(title)s, ...)`.

## PostgreSQL and AI

- **pgvector** adds a `vector` column type and similarity search: `ORDER BY embedding <=> query_embedding LIMIT 5`. One database for your app data *and* your embeddings.
- **JSONB** stores LLM responses, tool calls and metadata without a fixed schema.
- **Full-text search** (`to_tsvector`, `to_tsquery`) gives keyword search for hybrid RAG.

## Common mistakes

- Double quotes for strings: `WHERE title = "milk"` means a *column* named milk. Use single quotes.
- `= NULL` instead of `IS NULL`.
- `UPDATE` / `DELETE` without `WHERE`.
- "connection refused": Postgres isn't running, or the host/port is wrong.
- "password authentication failed" / "database does not exist": the connection string doesn't match the user and database you created.
