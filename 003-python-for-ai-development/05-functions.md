# 5. Functions

Part of [Python for AI Development](resource.md).

Why it matters: helpers like `ask()`, prompt builders, and tools are all functions. Tool calling only works because Python lets you look up and call functions by name.

## Defining and calling

```python
def count_words(text: str) -> int:
    """Return the number of words in text."""
    return len(text.split())

count_words("hello there")     # 2
```

- `: str` and `-> int` are **type hints** ([note 9](09-type-hints.md)). Python doesn't enforce them.
- The triple-quoted line is a **docstring**: it documents the function and shows in editor hover help. Frameworks often send it to the model as the tool description.
- No `return` means the function returns `None`.

## Arguments

```python
def ask(prompt, model="gpt-4o-mini", temperature=0.7):
    ...

ask("Hi")                                 # defaults used
ask("Hi", "gpt-4o")                       # positional
ask("Hi", temperature=0)                  # keyword: skip model, set temperature
ask(prompt="Hi", temperature=0, model="x")  # any order with keywords
```

Prefer keyword arguments for options: `ask("Hi", temperature=0)` is clearer than `ask("Hi", "gpt-4o", 0)`.

### Keyword-only arguments

A bare `*` forces everything after it to be passed by name:

```python
def ask(prompt, *, model="gpt-4o-mini", temperature=0.7): ...
ask("Hi", temperature=0)     # ok
ask("Hi", "gpt-4o")          # TypeError
```

### The mutable default trap

Defaults are created **once**, when the function is defined:

```python
def add_message(msg, history=[]):        # BUG: one shared list for every call
    history.append(msg)
    return history

add_message("a")    # ["a"]
add_message("b")    # ["a", "b"]  <- surprise
```

Use `None` and create the list inside:

```python
def add_message(msg, history=None):
    if history is None:
        history = []
    history.append(msg)
    return history
```

## Returning several values

```python
def ask(prompt):
    ...
    return text, usage           # actually returns a tuple

answer, usage = ask("Hi")       # unpack it
```

## *args and **kwargs

```python
def log(*args, **kwargs):
    print(args)      # tuple of positional arguments
    print(kwargs)    # dict of keyword arguments

log(1, 2, level="info")    # (1, 2)  {'level': 'info'}
```

The most common use is **forwarding** options to another function:

```python
def ask(prompt, **kwargs):
    return client.responses.create(model=MODEL, input=prompt, **kwargs)

ask("Hi", temperature=0, max_output_tokens=50)    # both forwarded
```

## Unpacking into a call

`*` spreads a list into positional arguments; `**` spreads a dict into keyword arguments:

```python
def get_weather(city, unit="C"): ...

args = {"city": "Delhi", "unit": "F"}
get_weather(**args)          # same as get_weather(city="Delhi", unit="F")

point = [3, 4]
math.hypot(*point)           # same as math.hypot(3, 4)
```

This is how tool calls run: the model sends arguments as JSON, you `json.loads` them into a dict, then call `func(**args)`.

## Functions are values

A function can be stored in a variable, a list or a dict, and passed to another function.

```python
def add(a, b): return a + b
def multiply(a, b): return a * b

TOOLS = {"add": add, "multiply": multiply}     # no () -> store, don't call

name = "multiply"            # e.g. chosen by the model
TOOLS[name](3, 4)            # 12
```

This **dispatch dict** pattern replaces long `if name == ... elif ...` chains and is the core of every tool-calling agent.

Passing a function as an argument:

```python
def apply_to_all(func, items):
    return [func(x) for x in items]

apply_to_all(str.upper, ["a", "b"])     # ["A", "B"]
```

## lambda: tiny unnamed functions

```python
results = [{"doc": "a", "score": 0.4}, {"doc": "b", "score": 0.9}]
sorted(results, key=lambda r: r["score"], reverse=True)    # best first
max(results, key=lambda r: r["score"])                     # single best
```

Use `lambda` only for short one-liners, mostly as a `key=`.

## Scope

Variables created inside a function exist only inside it. A function can **read** module-level variables (like `MODEL` or `client`), but assigning to one inside a function creates a new local variable instead. Pass values in and return results out rather than using `global`.

**In 002:** `ask(prompt, **kwargs)` in [05_prompting_techniques.py](../002-llm-fundamentals/code/05_prompting_techniques.py); `AVAILABLE_FUNCTIONS[call.name](**arguments)` in [12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py).

## Common mistakes

- `TOOLS = {"add": add()}` calls the function immediately. Store `add`, not `add()`.
- Mutable defaults (`=[]`, `={}`).
- Forgetting `return`, then wondering why the result is `None`.

## Try it

Write a tiny calculator agent without an LLM: a dispatch dict of four functions, and a list of fake "tool calls" like `{"name": "add", "arguments": '{"a": 2, "b": 3}'}`. Loop over them, parse the arguments and print each result.
