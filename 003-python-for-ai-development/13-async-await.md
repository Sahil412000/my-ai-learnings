# 13. async and await

Part of [Python for AI Development](resource.md).

Why it matters: an LLM call spends seconds **waiting** on the network. If you have 50 documents to summarise, doing them one by one wastes almost all that time. `async` lets you send many requests and wait for them together. FastAPI, most agent frameworks and every SDK's `Async...` client are built on it.

## Sync vs async in one picture

```text
sync:   [call 1 ......][call 2 ......][call 3 ......]     ~3 x 2s = 6s
async:  [call 1 ......]
        [call 2 ......]
        [call 3 ......]                                   ~2s
```

Async helps with **waiting** (network, disk, APIs). It doesn't make CPU-heavy work (maths, parsing) faster.

## The syntax

```python
import asyncio

async def fetch_answer(question: str) -> str:    # async def -> a "coroutine function"
    await asyncio.sleep(1)                        # pause here; other tasks run meanwhile
    return f"answer to {question!r}"

async def main():
    answer = await fetch_answer("What is RAG?")   # await = wait for the result
    print(answer)

asyncio.run(main())                               # start the event loop (once, at the top)
```

Three rules:
1. `await` only works inside an `async def`.
2. Calling an async function **doesn't run it**: `fetch_answer("x")` returns a coroutine object. You must `await` it (or pass it to `gather`).
3. `asyncio.run(...)` starts everything, once, from normal code. (In Jupyter, just `await main()` at the top level; the notebook already has a loop running.)

## Running many at once: gather

```python
async def main():
    questions = ["What is RAG?", "What is an agent?", "What is a token?"]
    answers = await asyncio.gather(*(fetch_answer(q) for q in questions))
    # answers come back in the same order as questions
```

This takes about 1s total, not 3s.

## Limiting concurrency: Semaphore

Sending 500 requests at once hits rate limits. A semaphore allows only N at a time:

```python
async def main():
    limit = asyncio.Semaphore(5)              # at most 5 in flight

    async def limited(q):
        async with limit:                     # wait for a free slot
            return await fetch_answer(q)

    answers = await asyncio.gather(*(limited(q) for q in questions))
```

## Handling failures in gather

By default, the first exception is raised from `gather`. To collect errors instead:

```python
results = await asyncio.gather(*tasks, return_exceptions=True)
for r in results:
    if isinstance(r, Exception):
        print("failed:", r)
```

## Timeouts

```python
try:
    answer = await asyncio.wait_for(fetch_answer("slow"), timeout=10)
except asyncio.TimeoutError:
    answer = None
```

## Don't block the loop

Inside async code, use async versions of waiting functions:

| Blocks everything (avoid in async) | Use instead |
|---|---|
| `time.sleep(1)` | `await asyncio.sleep(1)` |
| `requests.get(url)` | `await httpx.AsyncClient().get(url)` |
| `OpenAI().responses.create(...)` | `await AsyncOpenAI().responses.create(...)` |

A blocking call freezes every other task until it finishes.

## With a real SDK

```python
import asyncio
from openai import AsyncOpenAI

client = AsyncOpenAI(base_url="https://openrouter.ai/api/v1", api_key=API_KEY)

async def ask(q: str) -> str:
    r = await client.responses.create(model=MODEL, input=q)
    return r.output_text

async def main():
    answers = await asyncio.gather(*(ask(q) for q in ["2+2?", "3+3?"]))
    print(answers)

asyncio.run(main())
```

Async streaming uses `async for`:

```python
stream = await client.responses.create(model=MODEL, input=q, stream=True)
async for event in stream:
    ...
```

## When to use it

- **Yes:** many independent LLM/API calls (batch summarising, evals, parallel tool calls), web servers, agents calling several tools at once.
- **No need:** a simple script making one call at a time. Sync code is easier to read and debug.

## Common mistakes

- `RuntimeWarning: coroutine ... was never awaited`: you called an async function without `await`.
- Using `time.sleep` or `requests` inside `async def`.
- `asyncio.run()` inside Jupyter: "cannot be called from a running event loop". Use `await` directly.
- No concurrency limit, then a wall of 429 errors.

## Try it

Write `fake_llm(q)` that does `await asyncio.sleep(1)` and returns a string. Time 10 calls one by one, then with `gather`, then with a semaphore of 1, 3 and 10.
