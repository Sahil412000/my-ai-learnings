# Tasks API

A small CRUD API for to-do tasks, built with FastAPI and PostgreSQL. It's the project for the [FastAPI + PostgreSQL CRUD notes](../resource.md); [the walkthrough](../05-project-walkthrough.md) explains every file.

## What you need

- Python 3.9 or later
- A PostgreSQL server. Pick **one** option below.

## Step 1: Start PostgreSQL

### Option A: Docker (recommended)

Install [Docker Desktop](https://www.docker.com/products/docker-desktop/), open it once, then from this folder:

```bash
docker compose up -d          # start PostgreSQL in the background
docker compose ps             # STATUS should say "healthy" after a few seconds
```

[docker-compose.yml](docker-compose.yml) creates the user `tasks_user`, password `tasks_password` and database `tasks_db`, which match `.env.example`. Data is kept in a Docker volume between restarts.

```bash
docker compose stop           # stop, keep data
docker compose down -v        # stop and DELETE all data
```

### Option B: Postgres.app (macOS, no Docker)

1. Install [Postgres.app](https://postgresapp.com/), open it and click **Initialize**.
2. Add its tools to your PATH (the site shows the one-line command), open a new terminal, then create the user and database:

```bash
psql -c "CREATE ROLE tasks_user LOGIN PASSWORD 'tasks_password';"
psql -c "CREATE DATABASE tasks_db OWNER tasks_user;"
```

### Option C: Free hosted PostgreSQL (nothing to install)

Create a free database on [Neon](https://neon.tech) or [Supabase](https://supabase.com), copy its connection string, and in step 2 set `DATABASE_URL` to it with `postgresql+psycopg://` at the start instead of `postgresql://`. Keep the `?sslmode=require` part.

## Step 2: Set up Python

```bash
cd 004-fastapi-postgresql-crud/tasks-api

python3 -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                   # edit DATABASE_URL only if you used option C
```

## Step 3: Run the API

```bash
uvicorn app.main:app --reload
```

On startup the app creates the `tasks` table if it doesn't exist. With `SQL_ECHO=true` in `.env`, the terminal shows every SQL statement it runs.

Open **http://127.0.0.1:8000/docs**, expand an endpoint, click **Try it out**, then **Execute**.

## Step 4: Try it from the terminal

In a second terminal:

```bash
# health check
curl http://127.0.0.1:8000/health

# create
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Buy milk", "description": "2 litres"}'

# list (with optional filters and paging)
curl http://127.0.0.1:8000/tasks
curl "http://127.0.0.1:8000/tasks?done=false&limit=5"

# read one
curl http://127.0.0.1:8000/tasks/1

# update only some fields
curl -X PATCH http://127.0.0.1:8000/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{"done": true}'

# delete (prints nothing: 204 No Content)
curl -i -X DELETE http://127.0.0.1:8000/tasks/1

# errors
curl http://127.0.0.1:8000/tasks/999                       # 404 not found
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" -d '{"title": ""}' # 422 validation error
```

## Step 5: Look inside the database

```bash
docker exec -it tasks-postgres psql -U tasks_user -d tasks_db     # option A
psql "postgresql://tasks_user:tasks_password@localhost:5432/tasks_db"   # option B
```

```sql
\dt
\d tasks
SELECT * FROM tasks ORDER BY id;
\q
```

Change a row in psql, then `GET` it through the API: same data.

## Endpoints

| Method | Path | Does | Success |
|---|---|---|---|
| GET | `/health` | API and database check | 200 |
| POST | `/tasks` | create a task | 201 |
| GET | `/tasks` | list tasks (`skip`, `limit`, `done`) | 200 |
| GET | `/tasks/{task_id}` | get one task | 200 |
| PATCH | `/tasks/{task_id}` | update some fields | 200 |
| DELETE | `/tasks/{task_id}` | delete a task | 204 |

## Files

```text
tasks-api/
├── docker-compose.yml     PostgreSQL in Docker
├── requirements.txt       Python packages
├── .env.example           settings template (copy to .env)
└── app/
    ├── main.py            FastAPI app and routes
    ├── config.py          reads .env
    ├── database.py        engine, sessions, get_db dependency
    ├── models.py          the tasks table (SQLAlchemy)
    ├── schemas.py         request/response shapes (Pydantic)
    └── crud.py            database functions
```

## Troubleshooting

| Error | Fix |
|---|---|
| `connection refused` on startup | PostgreSQL isn't running. Check `docker compose ps` or Postgres.app. |
| `password authentication failed` / `database "tasks_db" does not exist` | `DATABASE_URL` doesn't match the user and database you created. |
| `port 5432 already in use` (Docker) | Another Postgres is running. Stop it, or change the port to `"5433:5432"` in docker-compose.yml and in `DATABASE_URL`. |
| `Could not import module "app.main"` | Run uvicorn from the `tasks-api` folder. |
| `ModuleNotFoundError: fastapi` | Activate the venv: `source .venv/bin/activate`. |
| Changed `models.py` but the table didn't change | `create_all` doesn't alter existing tables. In psql: `DROP TABLE tasks;`, then restart the app. |
