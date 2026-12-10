# Response Payload

Part of [LLM Fundamentals notes](../resource.md) (video 52:59).

So far we used `response.output_text` to get the reply. That is fine for simple cases, but the response object holds more. Tool calls depend on understanding its full structure.

To see the raw data, the video uses a line that prints the raw JSON from OpenAI instead of the SDK's Python object.

## Top-level fields

| Field | What it is |
| --- | --- |
| `id`, `created_at`, `model` | Metadata: which model ran and when |
| `status` | Whether the response completed successfully |
| `temperature` and other parameters | Echoes of the parameters you sent |
| `usage` | Input, output and total tokens. This is your **billing meter**. |
| `output` | The answer. A **list**, and the most important field. |

The speaker says you will rarely need most of the metadata in day-to-day work.

## The `output` list

`output` is a list because one response can hold several things:

- a **message** (text the model wrote)
- a **function call** (the model asks you to run a tool; see [Tool calls](../tool-calls/why-tools.md))
- both, or an image as well as text

Each item has a `type`, an `id`, a `status` and a `content` field. For a plain text answer, the `output` list has one item with `type: "message"`. Illustrative shape:

```json
{
  "id": "resp_...",
  "model": "gpt-4o",
  "status": "completed",
  "usage": { "input_tokens": 20, "output_tokens": 30, "total_tokens": 50 },
  "output": [
    {
      "type": "message",
      "role": "assistant",
      "content": [
        { "type": "output_text", "text": "The square root of 49 is 7." }
      ]
    }
  ]
}
```

The text sits inside `output` → first item → `content` → the `text` field. The `content` is also a list, because a message can hold text, images or both.

## `output_text`

Digging through the list every time is tedious. `response.output_text` is a convenience property. It goes to the first output item and the first content item, then collects all the text output into one string.

See also: [Structured outputs](../structured-outputs/pydantic-structured-outputs.md), [Why tools?](../tool-calls/why-tools.md).
