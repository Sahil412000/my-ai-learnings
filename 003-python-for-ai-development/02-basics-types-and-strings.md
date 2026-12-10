# 2. Basics: Types and Strings

Part of [Python for AI Development](resource.md).

Why it matters: prompts are strings. Most of an LLM app is building strings to send and cleaning up strings that come back.

## Variables and basic types

```python
name = "Asha"          # str
age = 29               # int
score = 0.87           # float
is_active = True       # bool (capital T/F)
result = None          # None: "no value"

type(age)              # <class 'int'>
```

No declarations: a variable is created when you assign to it, and can later hold a different type.

### Converting types

```python
int("42")          # 42
float("0.5")       # 0.5
str(42)            # "42"
bool("")           # False
int("hello")       # ValueError
```

LLMs return text, so you often convert: `int(reply.strip())`.

### Numbers

```python
7 / 2      # 3.5   always a float
7 // 2     # 3     whole-number division
7 % 2      # 1     remainder
2 ** 10    # 1024  power
round(3.14159, 2)  # 3.14
1_000_000  # underscores make big numbers readable
```

## Strings

```python
s = "Hello, World"
len(s)              # 12
s[0]                # "H"
s[-1]               # "d"
s[0:5]              # "Hello"
s.lower()           # "hello, world"
s.upper()
s.replace("World", "AI")
s.split(", ")       # ["Hello", "World"]
", ".join(["a", "b", "c"])   # "a, b, c"
"  hi \n".strip()   # "hi"
s.startswith("Hell")         # True
"World" in s                 # True
```

Strings are **immutable**: methods return a new string. `s.upper()` doesn't change `s`; you need `s = s.upper()`.

### f-strings

```python
name, tokens, cost = "gpt", 1234, 0.004567
f"{name} used {tokens} tokens"     # insert values
f"{cost:.4f}"                      # 0.0046    -> 4 decimal places
f"{tokens:,}"                      # 1,234     -> thousands separator
f"{0.873:.1%}"                     # 87.3%     -> percentage
f"{name:<8}|"                      # "gpt     |" -> pad left-aligned to 8
f"{tokens:>8}|"                    # "    1234|" -> right-aligned
f"{name!r}"                        # "'gpt'"   -> repr: shows quotes, \n etc.
f"{tokens=}"                       # "tokens=1234" -> handy for debugging
```

### Multi-line strings: prompt templates

Triple quotes keep line breaks. This is how most prompts are written:

```python
SYSTEM_PROMPT = """You are a support assistant for Acme.
Rules:
- Answer in under 50 words.
- If unsure, say you don't know."""
```

Inside a function, indentation becomes part of the string. `textwrap.dedent` removes it:

```python
from textwrap import dedent

def build_prompt(question):
    return dedent(f"""
        Answer the question using only the context.
        Question: {question}
    """).strip()
```

### Templates filled later

An f-string fills in values immediately. To define a template once and fill it many times, use `.format()`:

```python
TEMPLATE = "Summarise this {kind} in {n} bullet points:\n\n{text}"
prompt = TEMPLATE.format(kind="article", n=3, text="...")
```

Watch out: literal `{` `}` in a template (for example a JSON example) must be doubled: `{{"name": "..."}}`.

### Adjacent strings join automatically

```python
msg = (
    "This is a long line "
    "split over two lines."
)
```

## None and truthiness

These count as false in an `if`: `None`, `False`, `0`, `0.0`, `""`, `[]`, `{}`. Everything else is true.

```python
reply = ""
if not reply:
    print("empty reply")

if result is None:        # use `is None`, not `== None`
    ...
```

`or` gives a fallback: `name = user_name or "Guest"`.

**In 002:** `if not api_key:` in [common.py](../002-llm-fundamentals/code/common.py), and f-strings with `:.2f` and `!r` across all scripts.

## Common mistakes

- Forgetting the `f`: `"{name}"` prints literally `{name}`.
- In Python 3.9–3.11, reusing the outer quote inside an f-string: `f"{d["k"]}"` is an error. Use `f"{d['k']}"`.
- Expecting `"5" + 5` to work. Convert first: `int("5") + 5`.
- Forgetting a space when joining adjacent strings.

## Try it

Write a function `format_usage(model, input_tokens, output_tokens, price_in, price_out)` that returns a line like `gpt-4o | 1,234 in | 56 out | $0.003645`. Prices are per million tokens.
