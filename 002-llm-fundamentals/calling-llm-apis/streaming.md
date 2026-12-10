# Streaming

Part of [LLM Fundamentals notes](../resource.md) (video 46:01).

Without streaming, you wait for the full response object. With streaming, the model sends each token as it is generated, so the answer appears word by word.

## The change

The video adds one parameter, `stream=True`, to the same call:

```python
stream = client.responses.create(
    model="gpt-4o",
    input="What is the square root of 49?",
    stream=True,
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
```

- With `stream=True` you get a **generator**, a Python object that emits values as they arrive, instead of one response object.
- You loop with `for ... in`, and each event is handled as it arrives.
- The video prints every event. Here the code keeps only the text chunks (`response.output_text.delta` events) so the output reads like a normal answer.

## Why it matters

- **Perceived speed:** users see output immediately instead of waiting for the full answer.
- **Matches the mechanism:** the model produces one token at a time (see [next-token prediction](../how-llms-work/next-token-prediction.md)), so streaming just exposes that loop.
- **Cost is unchanged:** you still pay for the same input and output tokens.

See also: [Conversations and usage](conversations-and-usage.md), [Provider comparison](provider-comparison.md).
