# 6. Modules, Packages and Scripts

Part of [Python for AI Development](resource.md).

Why it matters: real AI projects split into files: config, prompts, tools, the agent loop. You need to know how files import each other and how to run them.

## Imports

A **module** is any `.py` file. A **package** is a folder of modules.

```python
import json                              # whole module: json.loads(...)
import numpy as np                       # with a short alias
from pathlib import Path                 # one name
from common import MODEL, get_client     # names from your own common.py
```

Order by convention: standard library, then installed packages, then your own files, with a blank line between groups.

Avoid `from module import *`: you can't tell where names came from.

## A typical project layout

```text
my_agent/
├── .env
├── requirements.txt
├── main.py               # entry point: python main.py
└── app/
    ├── __init__.py       # makes app a package (can be empty)
    ├── config.py         # load .env, MODEL, client
    ├── prompts.py        # prompt templates
    ├── tools.py          # tool functions + definitions
    └── agent.py          # the loop
```

```python
# main.py
from app.agent import run_agent
from app.config import MODEL
```

Run from the project root (`python main.py`) so `app` can be found. Inside the package, `from .tools import TOOLS` (leading dot) means "from this same package".

## `if __name__ == "__main__":`

When you **run** a file, Python sets `__name__` to `"__main__"`. When you **import** it, `__name__` is the module name. So:

```python
# tools.py
def get_weather(city): ...

if __name__ == "__main__":
    # runs only with `python tools.py`, not on `import tools`
    print(get_weather("Delhi"))
```

Use it for quick tests of a module and for the entry point of scripts. Without it, importing a file runs all its top-level code, including any API calls.

Common shape:

```python
def main():
    ...

if __name__ == "__main__":
    main()
```

## Paths relative to the file

`open("prompts/system.txt")` is relative to the folder you ran Python **from**, not the file's folder. To be safe:

```python
from pathlib import Path
HERE = Path(__file__).parent
system_prompt = (HERE / "prompts" / "system.txt").read_text()
```

## Command-line arguments

### sys.argv

```python
import sys
# python ask.py "What is RAG?"
sys.argv          # ["ask.py", "What is RAG?"]
question = sys.argv[1] if len(sys.argv) > 1 else "Hello"
```

### argparse: proper CLI options

```python
import argparse

parser = argparse.ArgumentParser(description="Ask an LLM a question.")
parser.add_argument("question", help="the question to ask")
parser.add_argument("--model", default="gpt-4o-mini")
parser.add_argument("--temperature", type=float, default=0.7)
parser.add_argument("--stream", action="store_true", help="stream the answer")
args = parser.parse_args()

args.question, args.model, args.temperature, args.stream
```

```bash
python ask.py "What is RAG?" --temperature 0 --stream
python ask.py --help        # free help text
```

### Exiting

```python
sys.exit("OPENROUTER_API_KEY is not set")    # print to stderr and exit with code 1
sys.exit(0)                                  # success
```

**In 002:** every script does `from common import ...`; [12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py) reads the city from `sys.argv`; [common.py](../002-llm-fundamentals/code/common.py) uses `Path(__file__).parent / ".env"`.

## Common mistakes

- Circular imports: `a.py` imports `b.py` which imports `a.py`. Move shared code into a third module.
- A file and a folder with the same name as a library (`openai.py`, `langchain/`).
- Running a package file directly (`python app/agent.py`) breaks `from app...` imports. Run `python -m app.agent` from the project root instead.

## Try it

Write `ask.py` with the argparse example above, then run it with `--help` and with different options.
