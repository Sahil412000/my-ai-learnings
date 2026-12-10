# Max Tokens

Part of [LLM Fundamentals notes](../resource.md) (video 21:47).

**Max tokens** is the maximum number of tokens the model is allowed to generate in its response. It caps the output, not the input (the input is governed by the [context window](../how-llms-work/context-window.md)).

## Why it matters

- **Cost:** you pay for every output token. If you need a one-line answer, you don't want three paragraphs.
- **Safety and predictability:** max tokens is a hard cap that enforces short responses.

## Setting it too low or too high

- **Too low:** the model cuts off mid-sentence. The response is incomplete and confusing.
- **Too high:** you may pay for padding and unnecessary verbosity.

The right value depends on the use case:

| Task | Rough max tokens |
| --- | --- |
| Classification | about 10 to 20 |
| Detailed technical explanation | about 500 to 1,000 |

## The four decisions on every LLM call

Every time you make an LLM call, you make four decisions:

1. **System prompt**
2. **User prompt**
3. **Temperature**
4. **Max tokens**

Get these right and you have tight control over the model's behaviour. Get them wrong and you get inconsistent, expensive or off-topic responses.

See also: [Temperature](temperature.md), [System prompt](system-prompt.md).
