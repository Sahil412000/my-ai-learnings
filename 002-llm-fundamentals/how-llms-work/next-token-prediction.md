# Response Generation: Next-Token Prediction

Part of [LLM Fundamentals notes](../resource.md) (video 11:25).

An LLM is a **next-token prediction machine**. The model takes the list of numbers, predicts the next token, then the next, one token at a time, until the response is complete.

The video does not go into the internals (transformers, maths) because it is an applied AI course.

## Worked example

For the prompt `What is gravity?`:

| Loop | Model sees | Predicts |
| --- | --- | --- |
| 1 | `What is gravity?` | `Gravity` |
| 2 | `What is gravity? Gravity` | `is` |
| 3 | `What is gravity? Gravity is` | `a` |
| 4 | `What is gravity? Gravity is a` | `universal` |
| ... | ... | `force` ... |

Each predicted token is **appended** to the input, and the model looks at the whole thing again. This is the **prediction loop**.

- The model **never looks ahead** and **never plans** the full sentence.
- It only asks: *"Given everything I've seen so far (user input and my own output), which token comes next?"*

## Streaming (14:14)

Because the model produces one token at a time, it sends each token to your screen as soon as it is predicted. That is why ChatGPT and Claude appear to type word by word in real time.

## Common misconception (14:39)

People assume the model thinks through the full answer and then types it out. It doesn't. There is no plan, only repeated next-token prediction.

See also: [How an LLM works](how-llm-works.md), [Context window](context-window.md).
