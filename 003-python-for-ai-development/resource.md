# Python for AI Development

The Python you need to build LLM apps, RAG and agents. Each note explains the syntax with general examples, shows where it appears in the [LLM Fundamentals](../002-llm-fundamentals/resource.md) scripts, and ends with common mistakes and a small exercise.

Examples run on Python 3.9 (the macOS default). Newer syntax is marked **(3.10+)**, **(3.12+)** and so on.

## Topics

### Foundations

1. [Environment setup](01-environment-setup.md): venv, pip, requirements.txt, `.env` and API keys
2. [Basics: types and strings](02-basics-types-and-strings.md): conversions, f-strings, prompt templates, truthiness
3. [Data structures](03-data-structures.md): lists, dicts, tuples, sets, nested data, copies
4. [Control flow and comprehensions](04-control-flow-and-comprehensions.md): loops, `enumerate`, `zip`, agent-style `while` loops, comprehensions
5. [Functions](05-functions.md): arguments, `*args`/`**kwargs`, unpacking, dispatch dicts, `lambda`

### Structuring real projects

6. [Modules, packages and scripts](06-modules-and-scripts.md): imports, project layout, `__main__`, `argparse`
7. [Errors and retries](07-errors-and-retries.md): `try`/`except`, custom errors, exponential backoff
8. [Classes, dataclasses and Pydantic](08-classes-dataclasses-pydantic.md): classes, `@dataclass`, validation, JSON Schema
9. [Type hints](09-type-hints.md): `Optional`, `Literal`, `TypedDict`, `Callable`, how frameworks use hints

### Working with data

10. [Files, JSON and paths](10-files-json-and-paths.md): `pathlib`, `with`, JSON, JSONL, CSV
11. [Iterators and generators](11-iterators-and-generators.md): `yield`, chunking, batching, streaming

### Patterns used by AI frameworks

12. [Decorators and functools](12-decorators-and-functools.md): writing decorators, `@tool` registration, `@retry`, `lru_cache`
13. [async and await](13-async-await.md): parallel LLM calls, `gather`, semaphores, timeouts
14. [HTTP and APIs](14-http-and-apis.md): `httpx`, auth headers, a raw LLM call, a tool that calls a real API
15. [Useful standard library modules](15-useful-standard-library.md): `logging`, `collections`, `re`, `datetime`, `hashlib`
16. [NumPy and embeddings](16-numpy-and-embeddings.md): arrays, cosine similarity, top-k search

## Where each topic shows up in 002

| 002 script | Python it relies on |
|---|---|
| [common.py](../002-llm-fundamentals/code/common.py) | `.env` (1), `pathlib` (10), `sys.exit` (6) |
| [01_tokens.py](../002-llm-fundamentals/code/01_tokens.py) | `try`/`except KeyError` (7), f-string format specs (2) |
| [03_multi_turn_and_context.py](../002-llm-fundamentals/code/03_multi_turn_and_context.py) | lists of dicts, `append` (3) |
| [05_prompting_techniques.py](../002-llm-fundamentals/code/05_prompting_techniques.py) | `**kwargs` (5), generator expressions (4, 11) |
| [06_streaming.py](../002-llm-fundamentals/code/06_streaming.py) | iterating a stream (11), timing (15) |
| [07_naive_json_prompting.py](../002-llm-fundamentals/code/07_naive_json_prompting.py) | `json.loads`, `JSONDecodeError` (7, 10) |
| [08_pydantic_structured_outputs.py](../002-llm-fundamentals/code/08_pydantic_structured_outputs.py) | Pydantic models (8) |
| [09_response_payload.py](../002-llm-fundamentals/code/09_response_payload.py) | objects vs dicts (8), `enumerate` (4) |
| [12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py) | dispatch dict, `**args` unpacking (5), comprehensions (4), `json.dumps` (10), `sys.argv` (6) |

## Suggested path

- **Week 1:** notes 1–5. Then reread the 002 scripts: every line should make sense.
- **Week 2:** notes 6–11. Restructure the 002 tool loop into a small package (`config.py`, `tools.py`, `agent.py`) with Pydantic models and retries.
- **Week 3:** notes 12–16. Build a mini RAG: load a folder of `.md` files, chunk them with a generator, embed them, search with NumPy, and answer with an async LLM call.
