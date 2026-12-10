# 9. Type Hints

Part of [Python for AI Development](resource.md).

Why it matters: AI libraries read your type hints. Pydantic turns them into validation, and frameworks turn a function's hints into a tool's JSON Schema. They also make your editor's autocomplete work on SDK responses.

## The basics

```python
def chunk(text: str, size: int = 500) -> list[str]:
    ...

name: str = "Asha"
scores: list[float] = []
```

Python **does not check** hints when the code runs. `chunk(123)` still runs (and then fails inside). Tools check them: your editor, `mypy`, and Pydantic.

## Common hints

| Hint | Meaning | Example value |
|---|---|---|
| `int`, `float`, `str`, `bool` | basic types | `3` |
| `list[str]` | list of strings | `["a", "b"]` |
| `dict[str, int]` | dict with str keys, int values | `{"a": 1}` |
| `tuple[str, float]` | fixed-size pair | `("doc1", 0.9)` |
| `set[str]` | set of strings | `{"a"}` |
| `Optional[str]` | a str or `None` | `None` |
| `Union[int, str]` | either type | `5` or `"5"` |
| `Literal["a", "b"]` | only these exact values | `"a"` |
| `Any` | anything (no checking) | |
| `Callable[[str], int]` | a function taking a str, returning an int | `len` |
| `None` (as return) | returns nothing | |

Import the capitalised ones from `typing`:

```python
from typing import Any, Callable, Literal, Optional, Union
```

### Newer syntax

| 3.9 compatible | Newer equivalent |
|---|---|
| `Optional[str]` | `str \| None` **(3.10+)** |
| `Union[int, str]` | `int \| str` **(3.10+)** |
| `List[str]` (from typing) | `list[str]` (3.9+) |

You'll see the newer forms in most current code and docs.

## TypedDict: hints for dicts with fixed keys

Messages and payloads are dicts. `TypedDict` describes their shape without changing them:

```python
from typing import Literal, TypedDict

class Message(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str

history: list[Message] = [{"role": "user", "content": "Hi"}]
```

At runtime it's still a plain dict, but your editor now warns about `{"role": "usr"}`.

## Callable: hints for functions as values

```python
from typing import Callable

ToolFunc = Callable[..., str]          # any arguments, returns str (a type alias)
TOOLS: dict[str, ToolFunc] = {"get_weather": get_weather}
```

## How frameworks use hints

Many agent frameworks build a tool's schema from your function signature and docstring:

```python
def get_weather(city: str, unit: Literal["C", "F"] = "C") -> str:
    """Get the current weather for a city."""
```

becomes roughly:

```json
{
  "name": "get_weather",
  "description": "Get the current weather for a city.",
  "parameters": {
    "type": "object",
    "properties": {
      "city": {"type": "string"},
      "unit": {"type": "string", "enum": ["C", "F"], "default": "C"}
    },
    "required": ["city"]
  }
}
```

## Checking hints

```bash
pip install mypy
mypy my_file.py
```

Your editor (VS Code with Pylance) shows the same warnings as you type.

**In 002:** `def ask(prompt: str, **kwargs) -> str` in [05_prompting_techniques.py](../002-llm-fundamentals/code/05_prompting_techniques.py), `list[int]` in [01_tokens.py](../002-llm-fundamentals/code/01_tokens.py), and Pydantic fields in [08_pydantic_structured_outputs.py](../002-llm-fundamentals/code/08_pydantic_structured_outputs.py).

## Common mistakes

- Assuming hints are enforced at runtime. Only Pydantic (and similar) enforces them.
- `str | None` on Python 3.9: it fails when Pydantic or a framework evaluates the hint.
- Mutable default with a hint: `tags: list[str] = []` in a function signature is still the shared-default bug from [note 5](05-functions.md). (In a Pydantic model it's safe: Pydantic copies defaults.)

## Try it

Add hints to a function you've already written, then run `mypy` on it.
