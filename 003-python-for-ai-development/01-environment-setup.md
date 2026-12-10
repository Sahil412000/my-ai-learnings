# 1. Environment Setup

Part of [Python for AI Development](resource.md).

Why it matters: most "it doesn't work" problems in AI projects are environment problems: the wrong Python, a package installed in the wrong place, or a missing API key.

## Python versions

```bash
python3 --version
which python3
```

macOS ships Python 3.9 with the Xcode Command Line Tools. It works for everything in these notes, but many AI libraries now need **3.10 or later**. For new projects, install a current Python (for example with Homebrew: `brew install python`, or with `uv`, below).

Newer syntax mentioned in these notes is marked **(3.10+)** so you know it won't run on 3.9.

## Virtual environments (venv)

A venv is a private folder of packages for one project. Without it, every project shares one set of packages and their versions clash.

```bash
python3 -m venv .venv            # create it (once per project)
source .venv/bin/activate        # use it (every new terminal). Windows: .venv\Scripts\activate
which python                     # now points inside .venv
deactivate                       # stop using it
```

When it's active, `python` and `pip` mean the venv's copies, and your prompt usually shows `(.venv)`.

Never commit `.venv/` to git. Add it to `.gitignore`.

## pip and requirements.txt

```bash
pip install httpx                       # install one package
pip install "pydantic>=2.0"             # with a version rule
pip install -r requirements.txt         # install everything a project lists
pip list                                # what's installed
pip freeze > requirements.txt           # write exact installed versions
```

`requirements.txt` is a plain list, one package per line:

```text
openai>=1.80.0
python-dotenv>=1.0.0
pydantic>=2.0.0
```

`python3 -m pip install ...` is the safest form: it guarantees pip installs into the same Python you'll run.

### uv (optional, faster)

`uv` is a newer tool that replaces `venv` + `pip` and can install Python versions itself:

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
```

## API keys and .env

Keys never go in code. They go in a `.env` file that git ignores:

```text
# .env
OPENROUTER_API_KEY=sk-or-...
```

```python
import os
from dotenv import load_dotenv     # pip install python-dotenv

load_dotenv()                                   # reads .env into environment variables
api_key = os.getenv("OPENROUTER_API_KEY")       # None if missing
model = os.getenv("MODEL", "openrouter/free")   # with a default
```

Commit a `.env.example` with placeholder values so others know which variables to set.

**In 002:** [common.py](../002-llm-fundamentals/code/common.py) does exactly this and exits early with a clear message if the key is missing.

## Running code

```bash
python script.py                 # run a file
python script.py Delhi           # with an argument (see note 6)
python                           # interactive REPL: try lines one by one, exit()
python -m package_name           # run an installed module
```

The REPL is the fastest way to check what a line does. Use it constantly while learning.

## Common mistakes

- `ModuleNotFoundError` after installing: the venv isn't active, or you installed with a different `pip`. Run `which python` and `which pip`.
- Naming your file `openai.py`, `json.py` or `random.py`. Python imports your file instead of the library.
- Committing `.env`. If a key leaks, revoke it at the provider immediately.

## Try it

1. Create a test folder, make a venv in it, activate it and install `httpx`.
2. Run `which python` and `pip list` with the venv active and after `deactivate`, and compare.
