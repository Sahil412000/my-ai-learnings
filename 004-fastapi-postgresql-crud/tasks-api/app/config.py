"""Settings, read from the .env file next to the app folder."""

import os
from pathlib import Path

from dotenv import load_dotenv

# tasks-api/.env (this file is tasks-api/app/config.py, so go up two levels)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://tasks_user:tasks_password@localhost:5432/tasks_db",
)

# "true" in .env prints every SQL statement SQLAlchemy sends to PostgreSQL.
SQL_ECHO = os.getenv("SQL_ECHO", "false").lower() == "true"
