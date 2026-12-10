"""Settings from .env: DATABASE_URL, OPENROUTER_API_KEY, EMBEDDING_MODEL, EMBEDDING_DIM, SQL_ECHO."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# semantic-search-api/.env (this file is semantic-search-api/app/config.py, so go up two levels)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small")
# .env values are always strings; the vector(...) column and length checks need an int.
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "1536"))

SQL_ECHO = os.getenv("SQL_ECHO", "false").lower() == "true"

# Fail fast with a clear message instead of a confusing error later.
if not OPENROUTER_API_KEY:
    sys.exit("OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your key.")
if not DATABASE_URL:
    sys.exit("DATABASE_URL is not set. Copy .env.example to .env and add your connection string.")
