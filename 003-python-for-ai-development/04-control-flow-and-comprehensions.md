# 4. Control Flow and Comprehensions

Part of [Python for AI Development](resource.md).

Why it matters: chat loops, agent loops, filtering responses, processing batches of documents.

## if / elif / else

```python
if score >= 0.8:
    label = "relevant"
elif score >= 0.5:
    label = "maybe"
else:
    label = "irrelevant"
```

Comparisons can be chained: `0 <= temperature <= 2`.

### Conditional expression (one-line if)

```python
label = "long" if len(text) > 1000 else "short"
city = sys.argv[1] if len(sys.argv) > 1 else "Bangalore"
```

### match (3.10+)

```python
match event["type"]:
    case "text":
        ...
    case "tool_call":
        ...
    case _:
        ...
```

On 3.9, use `if/elif`.

## for loops

```python
for doc in documents: ...
for i in range(3): ...            # 0, 1, 2
for i in range(1, 10, 2): ...     # 1, 3, 5, 7, 9
```

### enumerate: index and item

```python
for i, chunk in enumerate(chunks, start=1):
    print(f"chunk {i}/{len(chunks)}")
```

### zip: loop over two lists together

```python
questions = ["2+2?", "Capital of France?"]
expected  = ["4", "Paris"]
for q, a in zip(questions, expected):
    print(q, a)
```

Useful in evaluation: compare model answers with expected answers. `zip` stops at the shorter list.

### .items(): loop over a dict

```python
for name, price in prices.items():
    print(name, price)
```

## while loops

Run until a condition changes. The agent loop is a `while`:

```python
steps = 0
while True:
    steps += 1
    response = call_model(messages)
    if not response.tool_calls:
        break                # done: the model gave a final answer
    if steps >= 10:
        break                # safety limit: never loop forever
    run_tools(response.tool_calls)
```

Always give a `while True` loop a maximum number of steps when an LLM decides when to stop.

### break, continue, else

```python
for doc in documents:
    if not doc["text"].strip():
        continue             # skip this one, go to the next
    if doc["id"] == target:
        break                # stop the loop entirely
```

## Comprehensions

A compact way to build a list, dict or set from another collection.

```python
[ <expression>  for <item> in <iterable>  if <condition> ]
```

```python
words = ["llm", "", "agent", "rag", ""]
[w.upper() for w in words if w]            # ["LLM", "AGENT", "RAG"]
[len(w) for w in words]                    # [3, 0, 5, 3, 0]

{w: len(w) for w in words if w}            # dict: {"llm": 3, "agent": 5, "rag": 3}
{doc["source"] for doc in docs}            # set of unique sources
```

AI examples:

```python
texts = [doc["text"] for doc in documents]                         # pull one field
user_msgs = [m["content"] for m in history if m["role"] == "user"] # filter by role
tool_calls = [item for item in output if item.type == "function_call"]
```

Nested loops read in the same order as normal loops:

```python
pairs = [(q, d) for q in queries for d in docs]   # every query with every doc
flat = [tag for doc in docs for tag in doc["tags"]]   # flatten a list of lists
```

### Generator expressions

Round brackets instead of square: values are produced one by one, without building a list.

```python
total_tokens = sum(len(t) for t in texts)
"\n\n".join(f"Q: {q}\nA: {a}" for q, a in examples)   # few-shot prompt
```

### any and all

```python
any(m["role"] == "system" for m in history)       # is there a system message?
all(isinstance(x, float) for x in embedding)      # are all values floats?
```

If a comprehension gets hard to read, write a normal loop.

**In 002:** the function-call filter in [12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py), the few-shot builder in [05_prompting_techniques.py](../002-llm-fundamentals/code/05_prompting_techniques.py), and `enumerate(response.output)` in [09_response_payload.py](../002-llm-fundamentals/code/09_response_payload.py).

## Common mistakes

- `range(1, 3)` is 1, 2. The end is excluded.
- `while True` with no `break` and no step limit.
- Reusing an exhausted generator: it's empty the second time.

## Try it

Given `answers` and `expected` lists, print the accuracy (fraction that match, ignoring case and spaces) using `zip` and a generator expression.
