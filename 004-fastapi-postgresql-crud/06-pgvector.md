# 6. pgvector: Vectors in PostgreSQL

Part of [FastAPI + PostgreSQL CRUD](resource.md).

pgvector is a PostgreSQL extension that adds a `vector` column type and operators to find the closest vectors. It turns Postgres into a vector database, so your app data and your embeddings live in the same place, in the same tables, queried with the same SQL.

## Quick recap: embeddings

An **embedding** is a list of numbers that represents the meaning of a text. Texts with similar meaning get vectors that point in similar directions. An embedding model (via an API) turns text into a vector:

```text
"How do I reset my password?"  ->  [0.012, -0.044, 0.091, ... 1536 numbers]
"I forgot my login details"    ->  [0.015, -0.039, 0.088, ...]   <- close to the first
"Best pizza in Naples"         ->  [-0.071, 0.020, -0.013, ...]  <- far away
```

Semantic search = embed the query, then find the stored vectors closest to it. The maths (cosine similarity, top-k) is in [003 note 16](../003-python-for-ai-development/16-numpy-and-embeddings.md). pgvector does the same thing inside the database.

## Why pgvector instead of a separate vector database

- One database: the text, its metadata and its embedding are one row. No syncing two systems.
- Plain SQL: filter by `WHERE user_id = 5`, `JOIN` to other tables, use transactions.
- Supabase and Neon have it built in, free.
- Dedicated vector databases (Pinecone, Qdrant, Weaviate) make sense at very large scale or for special features. For learning and most apps up to millions of rows, pgvector is enough.

## Enabling the extension

Extensions add features to a database. pgvector's extension name is **`vector`** (not "pgvector").

**Supabase:** Dashboard → **Database → Extensions** → search "vector" → enable. Or in the **SQL Editor**:

```sql
create extension if not exists vector with schema extensions;
```

**Neon / any Postgres with pgvector installed:**

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Check it's on:

```sql
SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';
```

Enable it once per database. It needs admin rights, which you have on Supabase/Neon.

On Supabase, the extension lives in the `extensions` schema. If you ever see `type "vector" does not exist`, write `extensions.vector(1536)` instead of `vector(1536)`.

## The vector column

```sql
CREATE TABLE items (
    id        BIGSERIAL PRIMARY KEY,
    content   TEXT NOT NULL,
    embedding vector(3)          -- 3 dimensions, for a toy example
);
```

- The number is the **dimension**: how many numbers each vector has. It must match your embedding model exactly (e.g. `text-embedding-3-small` → 1536).
- Inserting a vector of the wrong size is an error. That's useful: it catches mixing models.

| Type | Stores | Max dims with an index | Use |
|---|---|---|---|
| `vector(n)` | 4-byte floats | 2,000 | default choice |
| `halfvec(n)` | 2-byte floats | 4,000 | half the storage; large models (3072 dims) |
| `sparsevec(n)` | only the non-zero values | 1,000 non-zero | sparse/keyword-style embeddings |

### Inserting

A vector literal is a string that looks like a JSON array:

```sql
INSERT INTO items (content, embedding) VALUES
  ('cat',     '[1, 0.9, 0]'),
  ('kitten',  '[0.95, 1, 0.1]'),
  ('dog',     '[0.8, 0.3, 0.1]'),
  ('car',     '[0, 0.1, 1]'),
  ('truck',   '[0.1, 0, 0.9]');
```

## Distance operators

| Operator | Distance | Smaller = more similar? | Notes |
|---|---|---|---|
| `<=>` | cosine distance | yes | **use this for text embeddings** |
| `<->` | Euclidean (L2) distance | yes | straight-line distance |
| `<#>` | **negative** inner product | yes | negative so that "smaller is better" holds |
| `<+>` | L1 (Manhattan) distance | yes | rarely used for text |

**Cosine distance vs cosine similarity:**

```text
cosine_similarity = 1 - cosine_distance
```

| Similarity | Distance | Meaning |
|---|---|---|
| 1 | 0 | same direction (same meaning) |
| 0 | 1 | unrelated |
| -1 | 2 | opposite |

The database sorts by **distance** (ascending). Your API usually shows **similarity** to users, because "0.91 similar" reads better than "0.09 away".

## Top-k query: the core of semantic search

```sql
SELECT id, content,
       embedding <=> '[1, 1, 0]' AS distance,
       1 - (embedding <=> '[1, 1, 0]') AS similarity
FROM items
ORDER BY embedding <=> '[1, 1, 0]'
LIMIT 3;
```

Read it as: "for every row, measure how far its embedding is from the query vector, sort closest first, keep 3."

- `ORDER BY <distance> ASC` (the default) — never `DESC` with distance operators.
- `LIMIT k` is what makes it "top k".

### Try it yourself (Supabase SQL Editor)

1. Create the `items` table and insert the five rows above.
2. Run the query with `[1, 1, 0]` (an "animal-ish" vector). You should get cat, kitten, dog.
3. Run it with `[0, 0, 1]`. You should get car, truck first.
4. Swap `<=>` for `<->` and compare the distances.
5. `DROP TABLE items;` when done.

Doing this with 3 numbers first makes the 1536-number version much less mysterious.

## Filtering + vector search

Because it's just SQL, you can combine meaning with normal conditions:

```sql
SELECT id, content
FROM documents
WHERE user_id = 42 AND created_at > now() - interval '30 days'
ORDER BY embedding <=> $1
LIMIT 5;
```

This is a big advantage over many vector-only databases. (With an approximate index, heavy filtering can return fewer than `LIMIT` rows; pgvector 0.8+ has iterative scans to fix that: `SET hnsw.iterative_scan = relaxed_order;`.)

## Indexes: exact vs approximate search

Without an index, Postgres compares the query with **every** row (a sequential scan). That's **exact** and is completely fine up to tens of thousands of rows.

With many rows, add an **approximate nearest neighbour (ANN)** index. It's much faster but may occasionally miss a true top result (lower "recall").

| | HNSW | IVFFlat |
|---|---|---|
| How | graph of "neighbour" links between vectors | splits vectors into clusters, searches the nearest few |
| Query speed / recall | better | good |
| Build time / memory | slower, more memory | faster, less memory |
| Can create on an empty table? | **yes** | no: needs data first to build clusters |
| Recommendation | **default choice** | very large datasets with tight memory |

```sql
-- HNSW for cosine distance
CREATE INDEX ON documents USING hnsw (embedding vector_cosine_ops);
```

The **operator class must match the operator** you query with, or the index is ignored:

| You query with | Index operator class |
|---|---|
| `<=>` cosine | `vector_cosine_ops` |
| `<->` L2 | `vector_l2_ops` |
| `<#>` inner product | `vector_ip_ops` |

Tuning (optional): `SET hnsw.ef_search = 100;` searches more of the graph per query: higher recall, slower. The default is 40.

### Checking the index is used

```sql
EXPLAIN ANALYZE
SELECT id FROM documents ORDER BY embedding <=> '[...]' LIMIT 3;
```

Look for `Index Scan using ..._embedding_idx` vs `Seq Scan`. With only a few hundred rows, Postgres will **choose** a sequential scan because it's faster than using the index. That's expected, not a bug.

The index is only used when the query has the shape `ORDER BY embedding <op> <vector> LIMIT n`.

## From Python

`pip install pgvector`. It adds pgvector support to SQLAlchemy and psycopg.

### SQLAlchemy

```python
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import Mapped, mapped_column

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str]
    embedding = mapped_column(Vector(1536))
```

The column exposes distance methods matching the SQL operators:

| SQLAlchemy | SQL |
|---|---|
| `Document.embedding.cosine_distance(vec)` | `embedding <=> vec` |
| `Document.embedding.l2_distance(vec)` | `embedding <-> vec` |
| `Document.embedding.max_inner_product(vec)` | `embedding <#> vec` |

`vec` is a plain Python list of floats (or a NumPy array). You can use these in `select(...)`, `.order_by(...)` and `.label("distance")` like any other column expression.

`Base.metadata.create_all()` creates the table, but **not the extension**. Enable `vector` first (dashboard, SQL editor, or run `CREATE EXTENSION IF NOT EXISTS vector` from your app at startup).

### psycopg directly

```python
from pgvector.psycopg import register_vector
register_vector(conn)          # after connecting: lets you pass NumPy arrays as vectors
```

## Practical tips

- **One model per column.** Vectors from different models (or different `dimensions` settings) aren't comparable. Store the model name in a column so you know what produced each vector.
- **Embed the same way at write and query time.** Same model, same preprocessing.
- **Don't return embeddings from your API.** 1536 floats per row is a lot of JSON nobody needs.
- **Batch your embedding calls.** Embedding APIs accept a list of texts per request: faster and cheaper than one call per text.
- **Long texts get chunked.** Models have an input limit, and one vector for a whole book is too vague. RAG splits documents into chunks of a few hundred tokens and stores one row per chunk.
- **Similarity scores are relative.** "0.45" isn't universally good or bad; it depends on the model. Compare results to each other, and pick any cut-off threshold by testing.
- OpenAI's embeddings are normalised to length 1, so cosine and inner product give the same ranking. Cosine is the safe default for any model.

## Common mistakes

| Mistake | Symptom |
|---|---|
| Extension not enabled | `type "vector" does not exist` |
| Column dimension ≠ model output | `expected 1536 dimensions, not 3072` |
| `ORDER BY ... DESC` with `<=>` | you get the *least* similar rows |
| Index ops class doesn't match query operator | index never used |
| Treating distance as similarity | best results look like the "worst" scores |
| Storing embeddings as `float[]`, `JSONB` or text | no distance operators, no index |
| Mixing embedding models in one column | nonsense rankings |

## Next

Put it into practice: [Milestone 1: semantic search API](07-milestone-1-semantic-search.md).
