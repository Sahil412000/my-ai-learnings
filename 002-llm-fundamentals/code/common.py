"""Shared helpers for the LLM fundamentals scripts."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# Load OPENROUTER_API_KEY (and optionally OPENROUTER_MODEL) from code/.env
load_dotenv(Path(__file__).parent / ".env", override=True)

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# The video uses GPT-4o. OpenRouter model IDs carry a provider prefix.
# Override with OPENROUTER_MODEL in .env to try another model (e.g. openrouter/free).
MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")


def get_client() -> OpenAI:
    """Return an OpenAI-compatible client pointed at OpenRouter, or exit if no key is set."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        sys.exit("OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your key.")
    return OpenAI(base_url=OPENROUTER_BASE_URL, api_key=api_key, timeout=120, max_retries=5)


def section(title: str) -> None:
    """Print a visible heading so the output of each step is easy to find."""
    print(f"\n======== {title} ========")
