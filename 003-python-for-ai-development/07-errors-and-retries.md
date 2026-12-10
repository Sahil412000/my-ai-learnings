# 7. Errors and Retries

Part of [Python for AI Development](resource.md).

Why it matters: LLM APIs fail regularly: rate limits (429), timeouts, overloaded servers (5xx), and replies that aren't valid JSON. Production code expects this.

## Reading a traceback

Read from the **bottom**: the last line is the error type and message; the lines above show where it happened, with your own file's lines being the ones to look at.

```text
Traceback (most recent call last):
  File "agent.py", line 12, in <module>
    data = json.loads(reply)
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

## try / except

```python
try:
    data = json.loads(reply)
except json.JSONDecodeError as error:
    print(f"Bad JSON: {error}")
    data = None
```

Catch the **specific** error you expect. Other errors still crash, which is what you want for real bugs.

### Several errors

```python
try:
    value = int(data["count"])
except KeyError:
    print("count missing")
except (ValueError, TypeError):
    print("count is not a number")
```

### else and finally

```python
try:
    f = open("data.json")
except FileNotFoundError:
    print("no file")
else:
    print("runs only if no error happened")
finally:
    print("always runs, error or not: cleanup goes here")
```

## Raising errors

```python
def set_temperature(t: float) -> float:
    if not 0 <= t <= 2:
        raise ValueError(f"temperature must be between 0 and 2, got {t}")
    return t
```

Raise early with a clear message rather than letting bad values cause confusing errors later.

### Custom exceptions

```python
class ToolError(Exception):
    """A tool failed in a way the model should hear about."""

try:
    raise ToolError("weather API returned 500")
except ToolError as e:
    result = {"error": str(e)}     # send this back to the model as the tool output
```

In an agent, a failing tool usually shouldn't crash the program: catch the error and return it to the model as text, so it can retry or explain.

### Re-raising

```python
try:
    ...
except ValueError as e:
    raise RuntimeError("could not parse model output") from e    # keeps the original cause
```

## Retries with exponential backoff

Retry only errors that may succeed later (rate limit, timeout, 5xx). Wait longer each time, plus a little randomness ("jitter") so many clients don't retry at the same moment.

```python
import random
import time

class RateLimitError(Exception): ...

def call_with_retries(func, max_attempts=4, base_delay=1.0):
    for attempt in range(1, max_attempts + 1):
        try:
            return func()
        except (RateLimitError, TimeoutError) as error:
            if attempt == max_attempts:
                raise                                  # give up: re-raise the last error
            delay = base_delay * 2 ** (attempt - 1) + random.uniform(0, 0.5)
            print(f"attempt {attempt} failed ({error}), retrying in {delay:.1f}s")
            time.sleep(delay)
```

Delays: about 1s, 2s, 4s.

Don't retry errors that will fail every time: 400 (bad request), 401 (bad key), 402 (no credit).

The OpenAI SDK already retries some errors (`max_retries=5` in [002's common.py](../002-llm-fundamentals/code/common.py)). You still write retries for your own logic, like "retry if the JSON is invalid". The `tenacity` library provides a ready-made retry decorator ([note 12](12-decorators-and-functools.md)).

## Validate, don't trust

Model output is untrusted input. Check it before using it:

```python
reply = reply.strip()
if reply not in {"billing", "technical", "general"}:
    reply = "general"     # or retry, or raise
```

**In 002:** `except json.JSONDecodeError` in [07_naive_json_prompting.py](../002-llm-fundamentals/code/07_naive_json_prompting.py); `except BadRequestError` in [04_system_prompt_temperature_max_tokens.py](../002-llm-fundamentals/code/04_system_prompt_temperature_max_tokens.py); `except KeyError` fallback in [01_tokens.py](../002-llm-fundamentals/code/01_tokens.py).

## Common mistakes

- `except:` or `except Exception: pass` around everything. It hides bugs, including typos.
- Retrying forever with no limit.
- Retrying instantly in a tight loop, which makes rate limiting worse.

## Try it

Write a fake API function that raises `TimeoutError` 70% of the time (`random.random() < 0.7`) and call it through `call_with_retries`. Change the failure rate and the number of attempts and watch what happens.
