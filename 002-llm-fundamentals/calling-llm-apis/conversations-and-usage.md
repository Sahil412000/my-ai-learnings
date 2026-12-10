# Conversations and Usage

Part of [LLM Fundamentals notes](../resource.md) (video 41:35).

## Multi-turn conversations (41:35)

Products have back-and-forth conversations, so you send the **whole message history** in the `input` parameter as a list of messages with roles:

```python
response = client.responses.create(
    model="gpt-4o",
    input=[
        {"role": "user", "content": "My name is Harish."},
        {"role": "assistant", "content": "Nice to meet you, Harish."},
        {"role": "user", "content": "What is my name?"},
    ],
)

print(response.output_text)        # the model answers "Harish"
```

The model answers correctly only because the earlier turns are sent again. This is the stateless behaviour from [the context window](../how-llms-work/context-window.md): the API keeps no memory between calls.

## System prompt, temperature and max tokens (42:48)

The video adds the parameters from [prompting fundamentals](../prompting-fundamentals/README.md) to the call:

- **`instructions`**: the system message. The video sets a persona, "you are a helpful assistant who makes jokes", and the answer comes back with a joke.
- **`temperature`**: controls randomness, as covered in [temperature](../prompting-fundamentals/temperature.md).
- **`max_output_tokens`**: a **hard cap** on the output. The video sets it to 10, and the API rejects the value because it is below the minimum (16 in the run shown). At 20 the answer is cut off at the 20th token mid-joke, then it is set back to 100.

## Usage stats (cost)

The response also reports usage:

| Field | Meaning |
| --- | --- |
| Input tokens | Tokens sent to the model (system prompt, history, user input) |
| Output tokens | Tokens the model generated |
| Total tokens | Input plus output |

You pay per input and output token, so these numbers are the basis for cost management. Long history and long system prompts increase the input cost on every call.

See also: [Setup and first call](setup-and-first-call.md), [Max tokens](../prompting-fundamentals/max-tokens.md).
