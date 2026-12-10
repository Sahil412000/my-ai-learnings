# 11. Iterators and Generators

Part of [Python for AI Development](resource.md).

Why it matters: streaming responses are iterators, and generators are the natural way to chunk documents and batch requests without loading everything into memory.

## Iterables and iterators

Anything you can loop over with `for` is an **iterable**: lists, strings, dicts, files, ranges. Behind the scenes, `for` asks for an **iterator** and calls `next()` on it until it's exhausted:

```python
it = iter([10, 20])
next(it)     # 10
next(it)     # 20
next(it)     # StopIteration: nothing left
```

Lists can be looped over many times. Iterators (and generators, and streams) can be used **once**.

## Generators: functions that `yield`

A function with `yield` doesn't run when called. It returns a generator that produces values one at a time, pausing between them:

```python
def count_up(n):
    print("start")
    for i in range(n):
        yield i            # hand back one value and pause here
    print("end")

gen = count_up(3)          # nothing printed yet
for x in gen:              # "start", 0, 1, 2, "end"
    print(x)
```

Benefits:
- **Lazy:** values are made only when asked for. A generator over a 10 GB file uses almost no memory.
- **Streaming:** the caller can show each value as soon as it exists.

## AI example: chunking text

RAG splits documents into overlapping chunks before embedding them:

```python
def chunk_text(text: str, size: int = 200, overlap: int = 50):
    step = size - overlap
    for start in range(0, len(text), step):
        yield text[start:start + size]
        if start + size >= len(text):
            break

for chunk in chunk_text(long_document):
    ...
```

(Real splitters cut on sentences or tokens; this shows the shape.)

## AI example: batching

APIs limit how many items you can send per request (e.g. embeddings in batches of 100):

```python
def batched(items, size):
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch          # the last, smaller batch

for batch in batched(texts, 100):
    embeddings = embed(batch)
```

`itertools.batched(items, n)` does this built in **(3.12+)**.

## AI example: what streaming looks like

An SDK stream is an iterator of events. Your own code can wrap it with a generator that yields just the text:

```python
def stream_text(stream):
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta

for piece in stream_text(stream):
    print(piece, end="", flush=True)
```

`end=""` stops print adding a newline; `flush=True` shows the text immediately.

## Generator expressions

Like a list comprehension with round brackets. No list is built:

```python
total = sum(len(doc) for doc in docs)
```

## itertools: handy helpers

```python
from itertools import islice, chain

list(islice(big_generator, 5))       # first 5 items only
list(chain([1, 2], [3], [4, 5]))     # [1, 2, 3, 4, 5] -> join iterables
```

**In 002:** `for event in stream:` in [06_streaming.py](../002-llm-fundamentals/code/06_streaming.py), and the generator expression inside `"\n\n".join(...)` in [05_prompting_techniques.py](../002-llm-fundamentals/code/05_prompting_techniques.py).

## Common mistakes

- Looping over a generator or stream twice. The second loop gets nothing. Save to a list first if you need it twice.
- `print(gen)` shows `<generator object ...>`, not the values. Use `list(gen)` to see them (for small ones).
- Forgetting to yield the last partial batch.

## Try it

Write `read_jsonl(path)` as a generator that yields one parsed record per line, then count how many records have `"label": "billing"` without building a list.
