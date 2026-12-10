# 10. Files, JSON and Paths

Part of [Python for AI Development](resource.md).

Why it matters: you load documents for RAG, store prompts in files, save conversations, write evaluation results, and read datasets. JSON is how structured data moves between your code and the model.

## pathlib

`Path` objects are the modern way to work with file paths:

```python
from pathlib import Path

data_dir = Path("data")
file = data_dir / "notes.txt"         # join with /
file.name          # "notes.txt"
file.stem          # "notes"
file.suffix        # ".txt"
file.parent        # Path("data")
file.exists()
data_dir.mkdir(parents=True, exist_ok=True)   # create folders, no error if present

list(data_dir.glob("*.md"))           # md files in the folder
list(data_dir.rglob("*.md"))          # ...and all subfolders
```

Quick read/write:

```python
text = Path("doc.txt").read_text(encoding="utf-8")
Path("out.txt").write_text("hello", encoding="utf-8")
```

Always pass `encoding="utf-8"`: LLM text often contains non-ASCII characters (emoji, Hindi, curly quotes).

## Reading and writing with `with`

```python
with open("doc.txt", encoding="utf-8") as f:
    text = f.read()              # whole file as one string

with open("doc.txt", encoding="utf-8") as f:
    for line in f:               # one line at a time: fine for huge files
        print(line.rstrip("\n"))

with open("log.txt", "a", encoding="utf-8") as f:    # "w" overwrite, "a" append
    f.write("new line\n")
```

`with` is a **context manager**: it closes the file when the block ends, even if an error happens. You'll see `with` for other things that need cleanup too: HTTP clients, database connections, streams.

## JSON

| Function | Converts | Use |
|---|---|---|
| `json.loads(text)` | JSON string → Python | parse an LLM reply or API body |
| `json.dumps(obj)` | Python → JSON string | send data to a model or API |
| `json.load(f)` | JSON file → Python | read a file |
| `json.dump(obj, f)` | Python → JSON file | write a file |

The `s` means "string".

```python
import json

data = {"name": "Asha", "skills": ["python", "llms"], "active": True, "manager": None}

text = json.dumps(data)                              # '{"name": "Asha", ...}'
json.dumps(data, indent=2)                           # pretty
json.dumps({"city": "दिल्ली"}, ensure_ascii=False)    # keep non-English characters readable

json.loads(text)["skills"][0]                         # "python"

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
with open("data.json", encoding="utf-8") as f:
    loaded = json.load(f)
```

JSON vs Python: `true/false/null` ↔ `True/False/None`; JSON requires double quotes; JSON has no tuples or sets (tuples become lists, sets fail).

Objects that aren't plain dicts/lists need converting first: `json.dumps(model.model_dump())` for Pydantic, or `default=str` to stringify things like dates.

## JSONL: one JSON object per line

The standard format for datasets, fine-tuning data, eval results and logs. You can append one record at a time and read huge files line by line.

```python
records = [{"q": "2+2?", "a": "4"}, {"q": "Capital of France?", "a": "Paris"}]

with open("evals.jsonl", "w", encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r) + "\n")

with open("evals.jsonl", encoding="utf-8") as f:
    rows = [json.loads(line) for line in f if line.strip()]
```

## CSV

```python
import csv

with open("tickets.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):      # each row is a dict keyed by the header
        print(row["id"], row["text"])

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "label"])
    writer.writeheader()
    writer.writerow({"id": 1, "label": "billing"})
```

For heavier tabular work, `pandas` (`pd.read_csv`) is the usual next step.

## Loading a folder of documents

A typical first step for RAG:

```python
def load_docs(folder: Path) -> list[dict]:
    return [
        {"source": p.name, "text": p.read_text(encoding="utf-8")}
        for p in sorted(folder.glob("*.md"))
    ]
```

**In 002:** `json.loads(call.arguments)` and `json.dumps(result)` in [12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py); `response.to_json()` in [09_response_payload.py](../002-llm-fundamentals/code/09_response_payload.py); `Path(__file__).parent / ".env"` in [common.py](../002-llm-fundamentals/code/common.py).

## Common mistakes

- Opening with `"w"` when you meant `"a"`: the file is wiped.
- Forgetting `encoding="utf-8"` and getting `UnicodeDecodeError` on some machines.
- `json.loads` on a reply wrapped in ```` ```json ```` fences. Use structured outputs, or strip the fences first.
- Relative paths breaking when you run from a different folder. Build paths from `Path(__file__).parent`.

## Try it

Save a chat history (list of message dicts) to `chat.json`, load it back, add a message and save it again.
