# Few-Shot Prompting

Part of [LLM Fundamentals notes](../resource.md) (video 25:42).

Instead of only giving an instruction, you also give **examples** of what a good response looks like. You show the model the pattern you want it to follow.

- **One example:** called **one-shot** prompting.
- **Two or more examples:** called **few-shot** prompting.

The two terms are used interchangeably in the industry.

## Why it works

Recall the [prediction loop](../how-llms-work/next-token-prediction.md). The model always asks "given everything I've seen so far, what comes next?". When you put examples in the prompt, you steer the probability distribution. The model sees the pattern in the examples and continues it. That is not magic, just the prediction loop doing its job.

## Example: support ticket classifier

Goal: label tickets as `billing`, `technical` or `general`. Ticket: "I can't log into my account."

- **Zero-shot:** "Classify the support ticket into one of these categories: billing, technical, general." This is a good prompt, and it might work nine times out of ten. For critical automation, that one failure matters.
- **Few-shot:** the same instruction, plus several labelled example tickets, then the new ticket. The model has seen what the input looks like, what the output looks like, and the exact format. Less ambiguity, higher accuracy.

## Practical guidelines

- **How many examples?** In the speaker's experience, about **3 to 5** is the sweet spot. Beyond that you burn tokens without much gain.
- **What makes a good example?** Cover edge cases and variations, not just the easy, obvious ones.
- **When is it overkill?** For well-defined tasks where zero-shot already gives clean output.
- **Trade-off:** every example uses tokens in your context window, so there is always a balance between quality and cost. For high-stakes outputs where format and accuracy matter, few-shot is worth it. For simple tasks, zero-shot is fine.

See also: [Zero-shot prompting](zero-shot-prompting.md), [Chain-of-thought prompting](chain-of-thought-prompting.md), [Context window](../how-llms-work/context-window.md).
