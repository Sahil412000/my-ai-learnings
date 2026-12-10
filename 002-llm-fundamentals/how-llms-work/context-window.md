# Context Window

Part of [LLM Fundamentals notes](../resource.md) (video 08:41).

**An LLM has no memory.** Every API call starts completely fresh, with no knowledge of previous calls or sessions.

So how does ChatGPT or Claude seem to remember the conversation? The whole conversation is stuffed into one big text buffer and sent on **every single API call**:

```text
[ System prompt ]
[ User message 1 ]
[ Model reply 1 ]
[ User message 2 ]
[ Model reply 2 ]
[ Current user message ]   <- all of this is concatenated and sent fresh each time
```

**Definition:** the context window is the maximum number of tokens an LLM can process at a given time. It works a bit like human short-term memory.

Where models stood at the time of recording:

| Model | Context window |
| --- | --- |
| Claude Opus 4.7 | about 1M tokens |
| GPT 5.5 | close to 1M tokens |
| Gemini 3.1 | close to 1M tokens |

- 128K tokens is roughly 300 pages of text.
- 1M tokens is roughly an entire codebase.
- When the limit is exceeded, **older messages get ignored** by the model.
- You will hit this limit sooner than you expect. Strategies like **chunking and RAG** (covered later in the course) help work around it.

See also: [Tokens](tokens.md), [Next-token prediction](next-token-prediction.md).
