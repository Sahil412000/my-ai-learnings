# Naive JSON Prompting

Part of [LLM Fundamentals notes](../resource.md) (video 47:14).

Software runs on structured data, not English text. So the goal is to get the model to return data your code can read directly.

## Attempt 1: ask in plain English

The task: "Give me the name, age and city of a fictional person."

- The model replies with a friendly sentence and the details inside it, e.g. "Sure, here's a fictional person: name, age, city..."
- That is a **string**, and it is hard to parse reliably in a software system.
- Even when the content is right, `response.output_text` is still one string. Checking its type confirms it.

## Attempt 2: ask for JSON in the system prompt (the "naive fix")

```python
response = client.responses.create(
    model="gpt-4o",
    instructions="You are a helpful assistant. Respond in JSON format.",
    input="Give me the name, age and city of a fictional person.",
)
print(response.output_text)
```

This sometimes works, but it is not reliable in production:

- The model may wrap the JSON in a markdown code block (` ```json ... ``` `).
- It may change key names.
- It may add extra fields.
- The output is still a **string**, so you need custom clean-up logic to strip the markdown and parse it.

## The core problem

"Respond in JSON" in the prompt is only a **suggestion**. The model can ignore it. Prompting alone cannot guarantee the shape of the output.

The fix is to enforce the shape, which is the next topic: [Pydantic structured outputs](pydantic-structured-outputs.md).

See also: [Pydantic structured outputs](pydantic-structured-outputs.md), [System prompt](../prompting-fundamentals/system-prompt.md).
