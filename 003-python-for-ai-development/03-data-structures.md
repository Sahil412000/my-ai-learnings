# 3. Data Structures

Part of [Python for AI Development](resource.md).

Why it matters: chat history, tool definitions, API payloads, documents with metadata: all of it is lists and dicts nested inside each other.

| Type | Syntax | Ordered | Changeable | Typical AI use |
|---|---|---|---|---|
| list | `[1, 2, 3]` | yes | yes | chat history, batches of documents |
| dict | `{"k": "v"}` | yes (insertion order) | yes | one message, JSON payloads, config |
| tuple | `(1, 2)` | yes | no | fixed pairs, e.g. `(text, label)` |
| set | `{1, 2}` | no | yes | de-duplicating, fast "have I seen this?" |

## Lists

```python
docs = ["intro.md", "setup.md"]
docs.append("faq.md")           # add one item
docs.extend(["a.md", "b.md"])   # add several (same as docs += [...])
docs.insert(0, "index.md")      # add at a position
docs.pop()                      # remove and return the last item
docs.remove("setup.md")         # remove by value
len(docs), "faq.md" in docs
sorted(docs)                    # new sorted list
docs.sort(reverse=True)         # sort in place
```

### Slicing

`list[start:end]`, end excluded. Works on strings too.

```python
nums = [0, 1, 2, 3, 4, 5]
nums[1:4]     # [1, 2, 3]
nums[:2]      # [0, 1]        first two
nums[-2:]     # [4, 5]        last two
nums[::2]     # [0, 2, 4]     every second
nums[::-1]    # [5, 4, 3, 2, 1, 0]  reversed
```

Trimming chat history to the last 10 messages: `history = history[-10:]`.

## Dicts

```python
msg = {"role": "user", "content": "Hi"}
msg["content"]                  # "Hi"
msg["name"] = "Asha"            # add or update
msg.get("tool_calls")           # None instead of KeyError
msg.get("tool_calls", [])       # with a default
"role" in msg                   # True
del msg["name"]
msg.keys(), msg.values(), msg.items()
```

### Merging and updating

```python
defaults = {"temperature": 0.7, "max_tokens": 500}
overrides = {"temperature": 0}

{**defaults, **overrides}       # new dict, later keys win
defaults | overrides            # same, Python 3.9+
defaults.update(overrides)      # changes defaults in place
```

### Counting and grouping

```python
counts = {}
for label in ["billing", "tech", "billing"]:
    counts[label] = counts.get(label, 0) + 1
# {"billing": 2, "tech": 1}
```

`collections.Counter` and `defaultdict` do this more neatly ([note 15](15-useful-standard-library.md)).

## Tuples

```python
point = (3, 4)
x, y = point                     # unpacking
examples = [("I was charged twice", "billing"), ("App crashes", "tech")]
for text, label in examples: ...
```

Functions return several values as a tuple: `return answer, usage` → `answer, usage = ask(...)`.

## Sets

```python
seen = set()
for url in ["a", "b", "a"]:
    if url in seen:
        continue
    seen.add(url)

set(["a", "b", "a"])             # {"a", "b"}: de-duplicate
{"a", "b"} & {"b", "c"}          # {"b"}  intersection
{"a", "b"} | {"b", "c"}          # union
```

Checking `x in some_set` is instant even with millions of items; `x in some_list` checks one by one.

## Nested data

Real AI data is nested. Read it from the outside in:

```python
documents = [
    {
        "id": "doc-1",
        "text": "Refunds take 5 days.",
        "metadata": {"source": "faq.md", "tags": ["billing", "refunds"]},
    },
]
documents[0]["metadata"]["tags"][0]      # "billing"
```

## References and copies (important)

Assigning doesn't copy. Both names point to the **same** list:

```python
history = [{"role": "user", "content": "Hi"}]
backup = history
backup.append({"role": "assistant", "content": "Hello"})
len(history)     # 2: history changed too!
```

Copy when you need an independent version:

```python
import copy
shallow = history.copy()         # or list(history) or history[:]
deep = copy.deepcopy(history)    # also copies the dicts inside
```

A shallow copy is a new list holding the **same** dicts; changing `shallow[0]["content"]` still changes `history`. Use `deepcopy` for nested data you'll modify.

**In 002:** the message list in [03_multi_turn_and_context.py](../002-llm-fundamentals/code/03_multi_turn_and_context.py), tool definitions in [11_tool_definition_and_call.py](../002-llm-fundamentals/code/11_tool_definition_and_call.py), and `messages += response.output` in [12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py).

## Common mistakes

- `KeyError` from `d["missing"]`. Use `d.get(...)` when a key may be absent.
- `append([1, 2])` adds one item (a list). `extend([1, 2])` or `+=` adds two.
- Modifying a list while looping over it. Loop over a copy, or build a new list.

## Try it

Given a list of documents like the one above, build a dict mapping each tag to the list of document ids that have it.
