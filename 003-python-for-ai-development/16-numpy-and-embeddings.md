# 16. NumPy and Embeddings

Part of [Python for AI Development](resource.md).

Why it matters: an **embedding** is a list of numbers (a vector) that represents the meaning of a piece of text. Texts with similar meanings get similar vectors. Semantic search, RAG and recommendation all come down to: compare vectors, pick the closest. NumPy does that fast.

`pip install numpy`. Always imported as `np`.

## Arrays

```python
import numpy as np

v = np.array([0.1, 0.3, 0.5])        # 1-D array: one embedding
v.shape                              # (3,)
v.dtype                              # float64

m = np.array([[0.1, 0.3, 0.5],
              [0.2, 0.1, 0.9]])      # 2-D array: 2 embeddings, 3 dimensions each
m.shape                              # (2, 3) -> (rows, columns)
m[0]                                 # first row: first embedding
m[:, 0]                              # first column
```

Real embeddings have hundreds or thousands of dimensions (e.g. 1536), so a matrix of 10,000 documents has shape `(10000, 1536)`.

## Vectorised maths: no loops

Operations apply to every element at once, in fast compiled code:

```python
a = np.array([1.0, 2.0, 3.0])
b = np.array([4.0, 5.0, 6.0])
a + b            # [5. 7. 9.]
a * 2            # [2. 4. 6.]
a * b            # [ 4. 10. 18.]  element by element
a.sum(), a.mean(), a.max()
np.dot(a, b)     # 32.0 = 1*4 + 2*5 + 3*6
a @ b            # same as dot
np.linalg.norm(a)    # vector length: sqrt(1 + 4 + 9)
```

Replacing a Python `for` loop with a NumPy operation is often 100x faster.

## Cosine similarity

The standard way to compare embeddings: how closely two vectors point in the same direction. 1 = same meaning, 0 = unrelated.

```python
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
```

### One query against many documents at once

```python
docs = np.array([...])          # shape (n_docs, dim)
query = np.array([...])         # shape (dim,)

doc_norms = np.linalg.norm(docs, axis=1)      # one length per row: shape (n_docs,)
scores = (docs @ query) / (doc_norms * np.linalg.norm(query))   # shape (n_docs,)
```

`axis=1` means "along each row". `docs @ query` does every dot product in one step.

Many embedding APIs return vectors already normalised to length 1. Then cosine similarity is just `docs @ query`.

## Top-k: the most similar documents

```python
k = 3
top = np.argsort(scores)[::-1][:k]     # indices sorted by score, highest first, first k
for i in top:
    print(f"{scores[i]:.3f}  {texts[i]}")
```

- `np.argsort` returns the **indices** that would sort the array (ascending).
- `[::-1]` reverses to descending.
- `[:k]` keeps the first k.

That's the "retrieve" step of RAG. A vector database does the same thing, with indexing so it stays fast for millions of vectors.

## Converting to and from Python lists

APIs return plain Python lists; JSON can't hold NumPy arrays:

```python
vec = np.array(response_embedding)     # list -> array
vec.tolist()                           # array -> list (for JSON)
np.save("embeddings.npy", matrix)      # fast binary save
matrix = np.load("embeddings.npy")
```

## Common mistakes

- Shape mismatches: `(n, 1536) @ (768,)` fails. Print `.shape` whenever something breaks.
- `json.dumps(array)` fails. Use `.tolist()`.
- Comparing embeddings from **different** models: their vectors aren't comparable.
- Looping over rows in Python to compute scores, instead of one matrix operation.

## Try it

Make 4 hand-made 3-number "embeddings" (e.g. dimensions for money, tech, travel), a query vector, and rank them with cosine similarity and `argsort`.
