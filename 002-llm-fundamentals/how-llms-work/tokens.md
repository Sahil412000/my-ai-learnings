# Tokens

Part of [LLM Fundamentals notes](../resource.md) (video 03:40).

A **token** is a chunk of text. It can be a whole word, part of a word, or a punctuation mark. The **tokenizer** is the component that does the splitting. It is the bridge between human language and maths.

| Text | Tokenization (from the video's demo) |
| --- | --- |
| `hello` | 1 token (word kept whole) |
| `Hello` | 1 token, but a **different** token from `hello` (capitalisation matters) |
| `unhappiness` | 2 tokens: `un` + `happiness` |
| A JSON-like string | 9 tokens (expensive) |

Key points:

- **Rule of thumb:** 1 token is about 0.75 English words, so 1,000 tokens is about 750 words.
- **Code, JSON and non-English text** use more tokens than plain English prose, so you burn through tokens faster.
- Tokens look like words to us only for readability. Each token maps to a **unique ID**. For example, `hello` might be `9906`, and `unhappiness` becomes two IDs (the video uses `1327` for `un` as an illustration).
- The model never sees letters, only a sequence of numbers.
- The exact reason a word is split a certain way involves more complex maths, which the video skips for now.

## Why AI engineers care about tokens (08:12)

Everything in an LLM is measured in tokens:

- **Cost:** you pay per token in and per token out
- **Speed:** more tokens sent means a slower response
- **Limits:** the context window is measured in tokens

See also: [How an LLM works](how-llm-works.md), [Context window](context-window.md).
