# Chain-of-Thought Prompting

Part of [LLM Fundamentals notes](../resource.md) (video 30:01).

For questions that need several steps of reasoning (a maths problem, a logic puzzle, a complex business decision), the model can get the answer wrong when asked directly. Adding the words **"think step by step"** often makes it correct.

## Why it works

Recall the [prediction loop](../how-llms-work/next-token-prediction.md). Every token the model generates becomes part of the context for the next token.

- **Without chain of thought:** the model jumps straight to the answer token. That is a lot of pressure to get the answer right in one token.
- **With chain of thought:** the model writes out its reasoning first. Those reasoning tokens become part of the context, so it is effectively thinking out loud, and that thinking guides the final answer.

It is the same model with the same parameters. The only change is a nudge to reason out loud.

## Worked example: apples

> A store sells apples for $1.5 each. Maya buys four apples and pays with a $10 note. She then buys two more apples. How much money does she have left?

- **Without chain of thought:** the model may output a number directly, such as $4 or $2, and get the calculation wrong.
- **With chain of thought** ("think step by step"):
  1. Four apples at $1.5 each = $6
  2. Paid $10, so change = $4
  3. Two more apples at $1.5 each = $3
  4. $4 minus $3 = **$1 left** (the correct answer, which the reasoning steps lead to)

## When to use it

| Situation | Use chain of thought? |
| --- | --- |
| Multi-step maths or logic problem | Yes, always |
| Complex classification with edge cases | Yes |
| Simple factual Q&A | No, it is overkill and wastes tokens |
| Creative writing | No, reasoning steps don't help |

See also: [Zero-shot prompting](zero-shot-prompting.md), [Few-shot prompting](few-shot-prompting.md), [Prompting techniques overview](README.md).
