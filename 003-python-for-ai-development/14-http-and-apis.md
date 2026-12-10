# 14. HTTP and APIs

Part of [Python for AI Development](resource.md).

Why it matters: tools call APIs (weather, search, your company's backend), and every LLM SDK is just a wrapper around HTTP requests. Knowing the raw request helps you debug, and lets you use providers or features the SDK doesn't support yet.

## The basics of HTTP

| Part | What it is | Example |
|---|---|---|
| Method | what to do | `GET` read, `POST` send/create |
| URL | where | `https://openrouter.ai/api/v1/chat/completions` |
| Headers | metadata | `Authorization: Bearer sk-...`, `Content-Type: application/json` |
| Body | data sent (POST) | JSON |
| Status code | result | 200 ok, 400 bad request, 401 bad key, 429 rate limited, 500 server error |

## httpx (or requests)

`pip install httpx`. `requests` has almost the same API but no async support; `httpx` does both, which is why the OpenAI SDK uses it.

### GET with query parameters

```python
import httpx

response = httpx.get(
    "https://api.example.com/search",
    params={"q": "python", "limit": 5},    # becomes ?q=python&limit=5
    timeout=10,                            # always set a timeout
)
response.status_code      # 200
response.json()           # parse the JSON body into a dict
response.text             # raw body as a string
```

### POST with a JSON body and an API key

```python
response = httpx.post(
    "https://api.example.com/items",
    headers={"Authorization": f"Bearer {api_key}"},
    json={"name": "widget"},              # dumps to JSON and sets Content-Type for you
    timeout=30,
)
response.raise_for_status()               # raise an error for 4xx/5xx
data = response.json()
```

### Errors

```python
try:
    response = httpx.get(url, timeout=10)
    response.raise_for_status()
except httpx.TimeoutException:
    ...                                    # retry (see note 7)
except httpx.HTTPStatusError as e:
    print(e.response.status_code, e.response.text)   # the body usually explains the error
```

### Reusing a client

For many requests, a `Client` reuses connections (faster) and holds shared settings:

```python
with httpx.Client(base_url="https://api.example.com", headers={"Authorization": f"Bearer {key}"}, timeout=30) as client:
    a = client.get("/users/1").json()
    b = client.get("/users/2").json()
```

Async version: `async with httpx.AsyncClient() as client: r = await client.get(...)` ([note 13](13-async-await.md)).

## An LLM call without the SDK

This is what an SDK sends for you. Chat Completions is the format almost every provider (OpenRouter, Groq, Together, Ollama, vLLM) accepts:

```python
import os
import httpx

response = httpx.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
    json={
        "model": "openrouter/free",
        "messages": [{"role": "user", "content": "Say hi in 3 words"}],
        "max_tokens": 50,
    },
    timeout=60,
)
response.raise_for_status()
body = response.json()
print(body["choices"][0]["message"]["content"])
print(body["usage"])
```

Compare: with the SDK you write `client.chat.completions.create(...)` and read `response.choices[0].message.content` with dots instead of brackets. Same data.

## A tool that calls a real API

```python
def get_weather(city: str) -> dict:
    """Tool: current temperature for a city (Open-Meteo, no key needed)."""
    geo = httpx.get("https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": city, "count": 1}, timeout=10).json()
    if not geo.get("results"):
        return {"error": f"city not found: {city}"}
    place = geo["results"][0]
    weather = httpx.get("https://api.open-meteo.com/v1/forecast",
                        params={"latitude": place["latitude"], "longitude": place["longitude"],
                                "current": "temperature_2m"}, timeout=10).json()
    return {"city": place["name"], "temperature_c": weather["current"]["temperature_2m"]}
```

Swap this in for the fake `get_weather` in [002's 12_tool_call_full_loop.py](../002-llm-fundamentals/code/12_tool_call_full_loop.py) and the agent reports real weather.

Note the tool returns `{"error": ...}` instead of raising: the model reads that and can tell the user.

## Common mistakes

- No `timeout`: a hung server freezes your program forever (requests' default).
- Hard-coding API keys in the URL or code. Read them from the environment.
- `json=` vs `data=`: `json=` sends JSON; `data=` sends form data. APIs for LLMs want `json=`.
- Ignoring the response body on errors. `print(response.text)` usually tells you exactly what's wrong.

## Try it

Call `https://api.github.com/repos/python/cpython` with httpx and print the star count.
