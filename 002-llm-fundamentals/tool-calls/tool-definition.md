# Tool Definition

Part of [LLM Fundamentals notes](../resource.md) (video 63:36).

The model cannot see your Python code. It reads only text, so you describe the function in a structured format called the **tool definition**.

## The Python function

```python
def get_weather(city: str) -> dict:
    # The video fakes this response. A real version would call a weather API.
    return {"city": city, "temperature": 28, "unit": "C", "condition": "sunny"}
```

## The tool definition

```python
tools = [
    {
        "type": "function",                 # standard value for function tools
        "name": "get_weather",              # must match the Python function name
        "description": "Gets the current weather for a given city.",
        "parameters": {
            "type": "object",               # always this
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The city to get weather for",
                }
            },
            "required": ["city"],           # the model must always provide city
        },
    }
]
```

## The fields

| Field | Purpose |
| --- | --- |
| `type` | `"function"` for a function tool |
| `name` | The tool's name |
| `description` | What the function does. The model uses this to decide when to call it. |
| `parameters` | The arguments: an object with `properties` and `required` |
| `properties` | Each argument's name, type and description |
| `required` | Arguments the model must provide |

Key points:

- You are sending the **description** of the function, not its body. The model never sees the code.
- If the function takes more arguments, add more entries under `properties`, each with a type and a description.
- Pass the list as `tools=tools` when you call the API.

See also: [Tool-call workflow](tool-call-workflow.md), [Running a tool call](running-a-tool-call.md).
