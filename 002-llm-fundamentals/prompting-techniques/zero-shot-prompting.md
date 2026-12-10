# Zero-Shot Prompting

Part of [LLM Fundamentals notes](../resource.md) (video 23:39).

**Zero-shot** means giving the model a task with **no examples**. You ask it to work out what you want purely from your instruction.

This is what we do every time we type into ChatGPT or Claude:

- "Summarize this article."
- "Translate this into French."
- "Is this customer review positive or negative?"

All of these are zero-shot prompts.

## Zero-shot is not the same as lazy

A common mistake is to think zero-shot means throwing a vague instruction at the model and hoping for the best. That is just a bad prompt. A good zero-shot prompt is still precise.

| Prompt | Problem |
| --- | --- |
| "Summarize this." (paragraph pasted in) | The model could return bullet points, paragraphs, long or short. Unpredictable. |
| "Summarize this in three bullet points, each under 15 words, for a non-technical audience." | Clear constraints. Same technique, far more predictable result. |

The more specific the instruction, the better the zero-shot output.

## When zero-shot works and when it struggles

- **Works well:** straightforward tasks such as classification, translation, summarisation and simple Q&A.
- **Struggles:** complex tasks, or when you need a very specific output format. That is where [few-shot prompting](few-shot-prompting.md) helps.

See also: [Few-shot prompting](few-shot-prompting.md), [Prompting techniques overview](README.md).
