# 12. Decorators and functools

Part of [Python for AI Development](resource.md).

Why it matters: AI frameworks use decorators everywhere: `@tool` to register a tool, `@retry` for flaky API calls, `@lru_cache` to avoid paying twice for the same call, `@app.post` in FastAPI, `@traceable` for tracing.

## The idea

A decorator is a function that takes a function and returns a new function that adds behaviour around it. The `@` line is shorthand:

```python
@timer
def summarise(text): ...

# is exactly the same as
def summarise(text): ...
summarise = timer(summarise)
```

## Writing one

```python
import functools
import time

def timer(func):
    @functools.wraps(func)            # keep the original name and docstring
    def wrapper(*args, **kwargs):     # accept any arguments
        start = time.perf_counter()
        result = func(*args, **kwargs)    # call the original
        print(f"{func.__name__} took {time.perf_counter() - start:.2f}s")
        return result                 # don't forget to return it
    return wrapper

@timer
def slow_add(a, b):
    time.sleep(0.5)
    return a + b

slow_add(2, 3)      # prints "slow_add took 0.50s", returns 5
```

`*args, **kwargs` ([note 5](05-functions.md)) lets the wrapper pass through whatever arguments the original takes.

## Decorators with arguments

`@retry(times=3)` needs one more layer: a function that **returns** a decorator.

```python
def retry(times=3, delay=1.0, exceptions=(Exception,)):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == times:
                        raise
                    print(f"{func.__name__} failed ({e}), retry {attempt}/{times - 1}")
                    time.sleep(delay * 2 ** (attempt - 1))
        return wrapper
    return decorator

@retry(times=3, exceptions=(TimeoutError,))
def call_llm(prompt): ...
```

In practice, use the `tenacity` library: `@retry(stop=stop_after_attempt(3), wait=wait_exponential())`.

## A registration decorator: how `@tool` works

A decorator doesn't have to wrap anything. It can record the function and return it unchanged:

```python
TOOLS = {}

def tool(func):
    TOOLS[func.__name__] = func       # register by name
    return func                       # return it unchanged

@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return f"Sunny in {city}"

@tool
def get_time(city: str) -> str:
    """Get the local time in a city."""
    return "10:30"

TOOLS          # {"get_weather": <function>, "get_time": <function>}
```

Combine this with the function's name, docstring and type hints ([note 9](09-type-hints.md)) and you can generate tool definitions automatically. That's what LangChain's `@tool` and the OpenAI Agents SDK's `@function_tool` do.

## functools

### lru_cache: remember results

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def embed(text: str) -> tuple:
    ...                              # expensive API call
    return tuple(vector)

embed("hello")      # calls the API
embed("hello")      # instant: returned from cache
embed.cache_info()  # hits, misses, size
```

Arguments must be hashable (str, int, tuple; not list or dict). Use it for deterministic calls only: caching a temperature-1 chat reply means the same "random" answer forever.

### partial: pre-fill arguments

```python
from functools import partial

def ask(prompt, model, temperature): ...

ask_fast = partial(ask, model="gpt-4o-mini", temperature=0)
ask_fast("What is RAG?")
```

## Built-in decorators you'll see

| Decorator | Does |
|---|---|
| `@property` | method read like an attribute ([note 8](08-classes-dataclasses-pydantic.md)) |
| `@staticmethod` | method that doesn't need `self` |
| `@classmethod` | method that gets the class (`cls`) instead of an instance; used for alternative constructors like `from_file` |
| `@dataclass` | generates `__init__`, `__repr__` ([note 8](08-classes-dataclasses-pydantic.md)) |

## Common mistakes

- Forgetting `return result` in the wrapper: the decorated function now returns `None`.
- Forgetting `@functools.wraps`: the function's name becomes `wrapper`, which breaks tool registration and logging.
- `@retry` vs `@retry()`: a decorator that takes arguments must be called, even with none.

## Try it

Combine `@tool` and `@timer` on the same function. Which order do they need to be in so the registered tool is the timed one?
