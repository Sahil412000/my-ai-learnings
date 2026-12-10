# 15. Useful Standard Library Modules

Part of [Python for AI Development](resource.md).

Why it matters: these built-in modules (no install needed) solve problems that come up in every AI project: logging what the agent did, keeping a sliding window of memory, counting labels, extracting values from text, and caching by content.

## logging: better than print

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("agent")

log.debug("full prompt: %s", prompt)       # hidden unless level=DEBUG
log.info("calling tool %s", name)
log.warning("retrying after rate limit")
log.error("tool failed: %s", error)
```

Why not `print`: levels let you switch detail on and off without deleting lines, every line gets a timestamp, and libraries (httpx, openai) log through the same system. `logging.getLogger("httpx").setLevel(logging.WARNING)` quiets a noisy library.

Never log API keys. Be careful logging full prompts that may contain user data.

## time and datetime

```python
import time
start = time.perf_counter()        # for measuring durations
...
elapsed = time.perf_counter() - start

time.time()                        # seconds since 1970, for timestamps

from datetime import datetime, timezone, timedelta
now = datetime.now(timezone.utc)
now.isoformat()                    # "2026-11-26T10:30:00.123456+00:00": good for logs/JSON
now.strftime("%Y-%m-%d %H:%M")     # custom format
now - timedelta(days=7)            # a week ago
```

Models don't know today's date. Put it in the system prompt: `f"Today is {date.today():%A, %d %B %Y}."`

## collections

### Counter: count things

```python
from collections import Counter
labels = ["billing", "tech", "billing", "general", "billing"]
c = Counter(labels)
c["billing"]           # 3
c.most_common(2)       # [("billing", 3), ("tech", 1)]
```

Useful for evaluating classifiers and for majority voting (ask the model 5 times, take the most common answer).

### defaultdict: dict with automatic default values

```python
from collections import defaultdict
by_source = defaultdict(list)
for chunk in chunks:
    by_source[chunk["source"]].append(chunk)     # no "if key not in dict" needed
```

### deque: a list with a maximum length

```python
from collections import deque
memory = deque(maxlen=6)            # keeps only the last 6 messages
for msg in conversation:
    memory.append(msg)              # oldest drops off automatically
messages = list(memory)
```

A simple sliding-window chat memory in one line.

## re: regular expressions

Pattern matching on text. Useful for pulling values out of model replies and cleaning text.

```python
import re

reply = "The answer is 42. Confidence: 0.87"
re.search(r"Confidence:\s*([\d.]+)", reply).group(1)     # "0.87"
re.findall(r"\d+", "3 apples and 12 pears")               # ["3", "12"]
re.sub(r"\s+", " ", "too    many   spaces")               # "too many spaces"

# pull JSON out of a ```json fenced block
m = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
json_text = m.group(1) if m else text
```

| Pattern | Matches |
|---|---|
| `\d` | a digit |
| `\w` | letter, digit or `_` |
| `\s` | whitespace |
| `.` | any character (except newline, unless `re.DOTALL`) |
| `+` / `*` / `?` | 1 or more / 0 or more / optional |
| `( )` | capture a group |
| `.*?` | as little as possible (non-greedy) |

Always use raw strings `r"..."` for patterns. `search` returns `None` when nothing matches, so check before calling `.group()`.

If you're using regex to parse model output a lot, switch to structured outputs.

## uuid and hashlib

```python
import uuid, hashlib
uuid.uuid4().hex                                   # random unique id: conversation ids, doc ids
hashlib.sha256("some text".encode()).hexdigest()   # same text -> same hash
```

A hash of the prompt makes a good cache key, and a good way to skip re-embedding documents that haven't changed.

## random

```python
import random
random.seed(42)                    # same "random" results every run: reproducible experiments
random.choice(examples)
random.sample(dataset, k=20)       # 20 items without repeats: pick eval samples
random.shuffle(items)              # in place
```

## textwrap

```python
from textwrap import dedent, shorten
dedent(prompt)                                   # remove common indentation from a triple-quoted string
shorten(long_text, width=80, placeholder="...")  # truncate for logs
```

## os and sys

```python
os.getenv("KEY", "default")        # environment variables
os.environ["KEY"]                  # KeyError if missing
sys.argv                           # command-line arguments
sys.exit("message")                # stop with an error
```

## Try it

Write `majority_vote(answers: list[str]) -> str` using `Counter`, normalising case and whitespace first.
