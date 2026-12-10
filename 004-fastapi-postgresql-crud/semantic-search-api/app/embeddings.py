"""Calls the embedding API: text in, list of floats out."""

from openai import OpenAI

from app.config import EMBEDDING_DIM, EMBEDDING_MODEL, OPENROUTER_API_KEY, OPENROUTER_BASE_URL

# Created once when this module is first imported, then reused by every call.
# OpenRouter speaks the OpenAI API, so the OpenAI SDK works with just a different base_url.
client = OpenAI(
    base_url=OPENROUTER_BASE_URL,
    api_key=OPENROUTER_API_KEY,
    timeout=30,      # seconds; embeddings are fast, so don't wait forever
    max_retries=3,   # the SDK retries rate limits and server errors for us
)


def get_embedding(text: str) -> list[float]:
    """Return the embedding vector for one piece of text."""
    # The embeddings endpoint, not responses/chat.completions.
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=text)

    # response.data has one item per input text; we sent one, so take [0].
    embedding = response.data[0].embedding

    # Catch a model/config mismatch here, with a clear message, instead of a
    # database error later when the vector doesn't fit the vector(EMBEDDING_DIM) column.
    if len(embedding) != EMBEDDING_DIM:
        raise ValueError(
            f"{EMBEDDING_MODEL} returned {len(embedding)} dimensions, "
            f"but EMBEDDING_DIM is {EMBEDDING_DIM}. Update .env to match."
        )
    return embedding
