# 7. Milestone 1: Semantic Search API (Practice Guide)

Part of [FastAPI + PostgreSQL CRUD](resource.md).

> **Goal:** a FastAPI service that accepts text, generates an embedding via an API, stores it in Postgres, and returns the **top 3 most similar** records using cosine similarity.

This is a guide, not a solution. Each step says **what** to do, gives **hints**, and ends with a **checkpoint** so you know it works before moving on. Try each step yourself before opening the hints. The [tasks-api](tasks-api/) project is your reference for structure: most of this milestone is "tasks-api, plus one vector column and one search query".

Estimated time: 4–6 hours spread over a few sessions.

## What you'll build

```text
POST /documents   {"content": "..."}               -> embed -> INSERT -> returns {id, content, created_at}
POST /search      {"query": "...", "k": 3}         -> embed -> ORDER BY embedding <=> query LIMIT k
                                                    -> returns [{id, content, similarity}, ...]
GET  /documents                                     -> list stored documents (no embeddings)
GET  /health                                        -> API + DB check
```

```text
           ┌────────────── POST /documents ──────────────┐
client ──► │ FastAPI ──► embedding API ──► vector[1536]   │
           │    │                                         │
           │    └──► INSERT (content, embedding) ──► Postgres + pgvector
           └──────────────────────────────────────────────┘
           ┌────────────── POST /search ─────────────────┐
client ──► │ FastAPI ──► embedding API ──► query vector   │
           │    │                                         │
           │    └──► SELECT ... ORDER BY embedding <=> q LIMIT 3
           │                         │                    │
client ◄── │ ◄── top 3 + similarity ─┘                    │
           └──────────────────────────────────────────────┘
```

## Before you start

Read [note 6: pgvector](06-pgvector.md), and do its "Try it yourself" SQL exercise in the Supabase SQL Editor. Ten minutes with 3-number vectors makes everything below easier.

Answer these in your own words first (write them down):
1. Why do we embed the **query** too, not just the stored documents?
2. Why must the query and the documents use the **same** embedding model?
3. Is a cosine distance of 0.1 good or bad? What's its similarity?

---

## Step 1: Choose your embedding API

You need an API that turns text into a vector. Pick one and note its **model name** and **output dimensions**: you'll need the dimension for the database column.

| Option | Model | Dimensions | Cost | Notes |
|---|---|---|---|---|
| **OpenRouter** (you have a key) | `openai/text-embedding-3-small` | 1536 | about $0.02 per million tokens | OpenAI-compatible: the `openai` SDK works with your existing `base_url` |
| OpenAI directly | `text-embedding-3-small` | 1536 | same | needs an OpenAI key |
| Google Gemini | `gemini-embedding-001` | 3072 (can request fewer) | free tier | different SDK; ask for 768 dims to stay under the index limit |

**Recommended:** OpenRouter with `openai/text-embedding-3-small`. Embedding a few hundred sentences costs a fraction of a cent, so your small credit balance is plenty.

**Checkpoint:** you know your model name and its dimension.

---

## Step 2: Enable pgvector in Supabase

Use the same Supabase project as tasks-api.

1. Enable the `vector` extension (Dashboard → Database → Extensions, or the SQL in note 6).
2. Verify with the `pg_extension` query from note 6.

**Checkpoint:** the query returns one row with `vector` and a version number.

---

## Step 3: Create the project

Make a new folder next to tasks-api: `004-fastapi-postgresql-crud/semantic-search-api/`.

1. Create a venv and activate it.
2. Create `requirements.txt` with what you need. You've used all of these except two:
   - `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `psycopg[binary]`, `python-dotenv`, `pydantic` (same as tasks-api)
   - `openai`: the SDK, for calling the embeddings endpoint
   - `pgvector`: the `Vector` column type for SQLAlchemy
3. Create `.env.example` and `.env` with these settings:

   ```text
   DATABASE_URL=postgresql+psycopg://...        # same as tasks-api
   OPENROUTER_API_KEY=...
   EMBEDDING_MODEL=openai/text-embedding-3-small
   EMBEDDING_DIM=1536
   SQL_ECHO=true
   ```

4. Add a `.gitignore` (copy tasks-api's).
5. Copy the folder layout from tasks-api: `app/__init__.py`, `config.py`, `database.py`, `models.py`, `schemas.py`, `crud.py`, `main.py`, plus one new file: **`embeddings.py`**.

<details><summary>Hint: what goes in config.py</summary>

The same pattern as tasks-api, with three more `os.getenv` values. Convert `EMBEDDING_DIM` to an `int`. Exit with a clear message if `OPENROUTER_API_KEY` is missing, like 002's `common.py` does.
</details>

**Checkpoint:** `pip install -r requirements.txt` succeeds and `python -c "import pgvector, openai, fastapi"` prints nothing (no error).

If `pip` can't find a version of `pgvector` for Python 3.9, install a newer Python (see [003 note 1](../003-python-for-ai-development/01-environment-setup.md)).

---

## Step 4: Get your first embedding, outside FastAPI

Build and test the hardest-to-debug piece on its own first.

In `app/embeddings.py`, write a function `get_embedding(text: str) -> list[float]`.

<details><summary>Hint 1: which SDK call</summary>

Create an `OpenAI` client exactly like 002's `common.py` (OpenRouter `base_url`, your key). Then the call is `client.embeddings.create(model=..., input=...)`. This is the **embeddings** endpoint, not `responses` or `chat.completions`.
</details>

<details><summary>Hint 2: where the numbers are in the response</summary>

`response.data` is a list with one item per input text. Each item has `.embedding` (the list of floats). Print the whole `response` once and find it yourself, like 002's response payload exercise.
</details>

<details><summary>Hint 3: create the client once</summary>

Create the client at module level, not inside the function, so every call reuses it.
</details>

Test it from the terminal, from the project folder:

```bash
python -c "from app.embeddings import get_embedding; v = get_embedding('hello world'); print(len(v), v[:5])"
```

**Checkpoint:** it prints `1536` (your dimension) and five small decimal numbers.

Experiment before moving on:
- Embed the same text twice. Are the vectors identical?
- Use NumPy (003 note 16) to compute the cosine similarity of "I love dogs" vs "I adore puppies", and vs "Interest rates rose". Which is higher? By how much?
- Find the token usage in the response. What does one embedding cost?

---

## Step 5: Design the table

Decide the columns before writing the model. Suggested:

| Column | Type | Why |
|---|---|---|
| `id` | integer primary key | |
| `content` | text, not null | the original text |
| `embedding` | `vector(1536)`, not null | its embedding |
| `model` | text | which model made the vector (see note 6's tips) |
| `created_at` | timestamptz, default now() | |

Then write the `Document` model in `models.py`.

<details><summary>Hint: the vector column</summary>

Import `Vector` from `pgvector.sqlalchemy` and use `mapped_column(Vector(EMBEDDING_DIM), nullable=False)`. Read the dimension from config, not a hard-coded number.
</details>

<details><summary>Hint: the extension at startup</summary>

`create_all` creates tables but not extensions. You already enabled `vector` in step 2. To make the app work on a fresh database too, run `CREATE EXTENSION IF NOT EXISTS vector` in the lifespan **before** `create_all` (with `engine.begin() as conn: conn.execute(text(...))`).
</details>

**Checkpoint:** start the app (even with no routes yet). In Supabase's **Table Editor** (or `\d documents` in psql), the `documents` table exists and `embedding` shows as `vector(1536)`.

---

## Step 6: Schemas

In `schemas.py`, create:

- **`DocumentCreate`**: request body with `content` (string, not empty, sensible max length).
- **`DocumentRead`**: response with `id`, `content`, `model`, `created_at`. **No embedding.**
- **`SearchRequest`**: `query` (string, not empty) and `k` (int, default 3, between 1 and 20).
- **`SearchResult`**: `id`, `content`, `similarity` (float).

Think: why should `DocumentRead` leave out the embedding? (Answer in note 6's tips.)

**Checkpoint:** you can explain why there are four schemas and what each one is for.

---

## Step 7: Store documents (the "C" in CRUD)

1. In `crud.py`: `create_document(db, content, embedding)`. Same pattern as `create_task` in tasks-api.
2. In `main.py`: `POST /documents` that:
   1. validates the body (`DocumentCreate`)
   2. calls `get_embedding(content)`
   3. calls `crud.create_document(...)`
   4. returns `DocumentRead` with status 201
3. Add `GET /documents` (list, without embeddings) and `GET /health`, copying tasks-api.

Keep the embedding call in the endpoint (or a small service function), not inside `crud.py`. `crud.py` should only talk to the database. Why is that a useful separation?

**Checkpoint:**
- `POST /documents` with `{"content": "The cat sat on the mat"}` returns 201.
- Supabase Table Editor shows the row, with a long vector in `embedding`.
- `SQL_ECHO` shows an `INSERT` with a huge vector parameter.

---

## Step 8: Add test data

Add these through `/docs` or curl. They cover four topics, so you can tell if search works:

```text
Pets:     "Cats are independent animals that love to nap in the sun."
          "Dogs need daily walks and lots of attention."
          "A puppy should be trained with patience and rewards."
          "Goldfish are easy pets for beginners."
Cooking:  "Pasta should be cooked in plenty of salted boiling water."
          "Baking bread requires flour, water, yeast and time."
          "A good curry starts with frying onions, garlic and spices."
Money:    "Interest rates affect how much your loan costs."
          "Index funds are a low-cost way to invest in the stock market."
          "Building an emergency fund protects you from surprise expenses."
Space:    "Mars is called the red planet because of iron oxide on its surface."
          "The James Webb telescope observes the universe in infrared light."
          "Black holes have gravity so strong that light cannot escape."
```

Optional: write a small `seed.py` script that posts them in a loop with `httpx` (003 note 14).

**Checkpoint:** 13 rows in the table.

---

## Step 9: Search (the core of the milestone)

1. In `crud.py`: `search_documents(db, query_embedding, k)` returning the k closest documents **and** their distance.
2. In `main.py`: `POST /search` that embeds the query, calls the search function, and returns `List[SearchResult]` with `similarity = 1 - distance`.

<details><summary>Hint 1: the SQL you're aiming for</summary>

```sql
SELECT id, content, embedding <=> :query AS distance
FROM documents
ORDER BY embedding <=> :query
LIMIT :k;
```

Write this in the Supabase SQL Editor first with a real vector if you like, then translate it to SQLAlchemy.
</details>

<details><summary>Hint 2: SQLAlchemy shape</summary>

Build the distance expression once: `distance = Document.embedding.cosine_distance(query_embedding)`. Then `select(Document, distance.label("distance")).order_by(distance).limit(k)`. Use `db.execute(stmt).all()`: each result row has the `Document` and the distance.
</details>

<details><summary>Hint 3: building the response</summary>

Loop over the rows and create `SearchResult(id=..., content=..., similarity=1 - distance)`. Round the similarity to 3–4 decimals so it's readable.
</details>

**Checkpoint:** these queries should return documents from the right topic, even though they share almost no words with them:

| Query | Expected top results |
|---|---|
| "my kitten sleeps all day" | cats, puppy, dogs |
| "how to save money for bad times" | emergency fund, index funds |
| "telescopes and planets" | James Webb, Mars |
| "what should I make for dinner" | curry, pasta, bread |

Look at the similarity numbers. What's the gap between a correct result and an unrelated one? This is semantic search: matching by **meaning**, not keywords.

---

## Step 10: Add an index and check it

1. Create an HNSW index with the operator class that matches `<=>` (note 6).
2. Run `EXPLAIN ANALYZE` on your search query in the SQL Editor.

**Checkpoint:** the index exists (`\d documents` lists it). The plan probably shows `Seq Scan` with 13 rows, and you can explain **why** that's correct (note 6, "Checking the index is used").

Optional: insert a few thousand rows of random vectors with SQL (`SELECT array_agg(random()) ...` cast to `vector`) and see when the plan switches to the index.

---

## Step 11: Handle the unhappy paths

Test each case and decide what status code it should return:

| Case | Expected |
|---|---|
| `{"content": ""}` | 422 (schema validation) |
| `{"query": "x", "k": 0}` or `k: 500` | 422 |
| Search with an empty table | 200 with `[]` |
| Wrong `OPENROUTER_API_KEY` | not a raw 500 traceback: catch the SDK error and return **502 Bad Gateway** or **503** with a clear `detail` |
| Embedding dimension ≠ column dimension (change `EMBEDDING_DIM` to test) | understand the error message; fix it in config |

Use `HTTPException` (note 2) and `try`/`except` around the embedding call (003 note 7). The SDK's errors live in `openai` (e.g. `openai.APIError`, `openai.AuthenticationError`).

**Checkpoint:** no request produces an unhandled traceback.

---

## Definition of done

- [ ] `vector` extension enabled
- [ ] `POST /documents` embeds and stores text, returns 201 without the embedding
- [ ] `POST /search` returns the top 3 by cosine similarity, with a similarity score
- [ ] Results are clearly topic-correct for the Step 9 queries
- [ ] HNSW index created with `vector_cosine_ops`
- [ ] API errors return clean 4xx/5xx JSON, not tracebacks
- [ ] Secrets only in `.env`, which is git-ignored
- [ ] A short `README.md` in your project: how to run it, endpoints, example requests

## Check your understanding

Answer these without looking:

1. What's the difference between cosine **distance** and cosine **similarity**, and which one does `ORDER BY` use?
2. Why can't you use `ORDER BY ... DESC` with `<=>`?
3. What happens if you switch embedding models after storing 1,000 documents? How would you migrate?
4. Why didn't Postgres use your HNSW index with 13 rows?
5. Why is the embedding call in the endpoint rather than in `crud.py`?
6. HNSW is "approximate". What does that mean for search results?

## Stretch goals

Pick any once the milestone works:

1. **Batch insert:** `POST /documents/batch` taking a list of texts, embedding them in **one** API call (`input` accepts a list).
2. **Metadata filter:** add a `category` column and an optional `category` filter to `/search` (a `WHERE` before `ORDER BY`).
3. **Similarity threshold:** an optional `min_similarity` that drops weak matches.
4. **Chunking:** accept a long text, split it into overlapping chunks with a generator (003 note 11), and store one row per chunk.
5. **Compare metrics:** add `metric: Literal["cosine", "l2", "inner_product"]` and compare rankings.
6. **Avoid re-embedding duplicates:** store a SHA-256 hash of the content (003 note 15) with a `UNIQUE` constraint.
7. **Mini RAG:** `POST /ask` that searches the top 3, puts them in a prompt as context, and asks an LLM (002) to answer using only that context. This is the next phase, and you'll have built it from parts you now understand.
