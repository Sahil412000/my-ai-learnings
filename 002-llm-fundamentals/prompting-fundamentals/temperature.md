# Temperature

Part of [LLM Fundamentals notes](../resource.md) (video 18:59).

**Temperature** is a parameter you pass when calling most LLM APIs. It controls **randomness**: how adventurous or cautious the model is when picking the next token.

## How it works

Recall the [prediction loop](../how-llms-work/next-token-prediction.md). At each step the model does not pick just one token. It computes a **probability distribution** over every possible next token. Illustrative example from the video, for "Objects fall due to ...":

| Candidate next token | Probability (illustrative) |
| --- | --- |
| `gravity` | 40% |
| `force` | 20% |
| (other tokens) | 15% and so on |

Temperature controls how the model **samples** from that distribution.

## Temperature values

| Value | Behaviour |
| --- | --- |
| `0` | Always picks the highest-probability token. Deterministic: the same question gives the same answer. |
| `1` | Samples randomly from the distribution. Occasionally picks lower-probability tokens. Responses feel more varied and creative. |
| `> 1` | Flattens the distribution further. Responses become increasingly unpredictable and eventually incoherent. |

## Practical guide

| Use case | Suggested temperature |
| --- | --- |
| Extracting data, classifying text, factual Q&A | up to about `0.2` |
| Summarising, Q&A, coding assistance | about `0.3` to `0.7` (experiment) |
| Creative writing | higher |

Rule of thumb: **if correctness matters, go low. If variety matters, go high.**

See also: [Max tokens](max-tokens.md), [User prompt](user-prompt.md).
