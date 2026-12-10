# Running a Tool Call

Part of [LLM Fundamentals notes](../resource.md) (video 66:12 to 71:55).

This is the full loop in code. The video walks through it one step at a time.

## 1. Ask with the tool attached

```python
import json

messages = [{"role": "user", "content": "What is the current weather in Bangalore?"}]

response = client.responses.create(
    model="gpt-4o",
    input=messages,
    tools=tools,
)
```

## 2. Look at what the model returned

The `output` list may contain a `function_call` item instead of a message. The video prints the raw JSON and sees `type: function call`, the tool name, and the arguments in JSON form, e.g. `city: "Bangalore"`.

```python
for item in response.output:
    if item.type == "function_call":
        name = item.name                   # "get_weather"
        args = json.loads(item.arguments)  # {"city": "Bangalore"}
        call_id = item.call_id             # links this call to its result
```

- `arguments` arrives as a **JSON string**, so `json.loads` converts it to a Python dict.
- The model only sends the instructions. **Your code** runs the function.

## 3. Run the function yourself

```python
result = get_weather(**args)              # get_weather(city="Bangalore")
```

## 4. Build the conversation history and send it back

The history needs three things, in this order:

1. the original **user message**
2. the **function call** the model made (the `item` above)
3. the **function call output**: your result, tied to the model's call with `call_id`

```python
messages.append(item)
messages.append({
    "type": "function_call_output",
    "call_id": call_id,                   # ties this result to the right call
    "output": json.dumps(result),         # the model reads strings, not objects
})

final = client.responses.create(model="gpt-4o", input=messages, tools=tools)
print(final.output_text)
```

## Why these details matter

- **`json.dumps(result)`**: the model can only read a string, so the dict is converted to JSON text.
- **`call_id`**: when the model makes several tool calls (the video mentions 5, 10 or 15 in a larger app), the ID shows which output belongs to which call.
- **The full history**: the model has no memory between calls, so it needs the question, its own call and the result in the same request.

> The video's loop handles one tool call. The `for` loop above is a sketch of how to handle more than one.

## What the demo showed

- The model did not touch the weather function or call any API. It read the question and the description, and asked for `get_weather("Bangalore")`.
- Your code did the work and sent the result back.
- The model used the result to write the final answer: "28°, sunny".
- Changing the city to Delhi in the same code gives an answer for Delhi, because the tool was run with that argument.

## The pattern behind every agent

> The model decides what to do. Your code executes it. The result goes back to the model.

Browsing the web, querying a database, sending emails or running code are all this loop with more tools. This is why the video calls tool calls the foundation of AI agents.

See also: [Tool-call workflow](tool-call-workflow.md), [Tool definition](tool-definition.md), [Response payload](../openai-response-payload/response-payload.md).
