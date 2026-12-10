# LLM Fundamentals: Revision Cheat Sheet

Quick brush-up for [LLM Fundamentals](resource.md). Each section links to the full note.

## 1. How LLMs work ([details](how-llms-work/README.md))

- An LLM is a **mathematical model**. It sees only **numbers**, never letters or words.
- Pipeline: text → **tokenizer** → token IDs → **LLM** → token IDs → **reverse tokenizer** → text.
- An LLM is a **next-token predictor**. It predicts one token at a time, appends it to the input, and repeats.
- It **never plans** the full answer ahead. Streaming works because each token is sent as soon as it is predicted.

### Tokens

- A token is a chunk of text: a word, part of a word, or punctuation.
- Rule of thumb: **1 token ≈ 0.75 English words**, so 1,000 tokens ≈ 750 words.
- Code, JSON and non-English text use **more tokens** per word.
- Tokens drive **cost** (paid per input and output token), **speed** and **limits**.

### Context window

- The maximum number of tokens an LLM can process at one time.
- LLMs are **stateless**. Every API call starts fresh, so the client resends the whole conversation each time.
- When the limit is exceeded, **older content is dropped**.
- Handle long inputs with **chunking** and **RAG**.

## 2. Prompting fundamentals ([details](prompting-fundamentals/README.md))

Every LLM call involves **four decisions**:

| Decision | What it controls |
| --- | --- |
| System prompt | Persona, rules, format, constraints (set by the engineer, hidden from the user) |
| User prompt | The request itself |
| Temperature | Randomness of token sampling |
| Max tokens | Cap on the length of the output |

### Message roles

- `system`: instructions to the model
- `user`: the user's input
- `assistant`: the model's response

### System vs user prompt

- The same user message can get very different answers under different system prompts.
- A weak system prompt gives a generic model. A strong one gives a product.

### Temperature

| Value | Behaviour |
| --- | --- |
| `0` | Always picks the most probable token. Deterministic. |
| `1` | Samples from the distribution. More varied. |
| `> 1` | Flattened distribution. Increasingly random, eventually incoherent. |

- Extraction, classification, factual Q&A: **up to about 0.2**
- Summarisation, Q&A, coding: **about 0.3 to 0.7**
- Creative writing: **higher**
- Rule: **correctness → go low. Variety → go high.**

### Max tokens

- Caps **output** length. You pay for every output token.
- Too low: the response is cut off mid-sentence.
- Too high: you may pay for padding and verbosity.

## 3. Prompting techniques ([details](prompting-techniques/README.md))

| Technique | What it is | Use when |
| --- | --- | --- |
| **Zero-shot** | Instruction only, no examples | Straightforward tasks: classification, translation, summarisation, simple Q&A |
| **Few-shot** (one-shot = 1 example) | Instruction plus examples of good output | Specific format or pattern needed, or zero-shot isn't consistent enough |
| **Chain of thought** | Ask for step-by-step reasoning ("think step by step") | Multi-step maths or logic, complex classification with edge cases |

- Zero-shot is not lazy. It still needs precise instructions with clear constraints.
- Few-shot: about **3 to 5 examples** is the usual sweet spot. Include edge cases. Each example costs tokens.
- Chain of thought works because the **reasoning tokens become context** for the answer tokens.
- Chain of thought is overkill for simple factual Q&A and not useful for creative writing.

## 4. Calling LLM APIs and streaming ([details](calling-llm-apis/README.md))

- Basic call: `client.responses.create(model=..., input=...)`. Read the text with `response.output_text`.
- The API is **stateless**. For multi-turn chats, resend the full message history in `input`.
- Main parameters: `instructions` (system prompt), `temperature`, `max_output_tokens` (hard cap).
- Usage stats show input, output and total tokens. These are the basis of cost.
- **Streaming:** `stream=True` returns events as tokens are generated. Print the `response.output_text.delta` events. The cost is the same, but users see output sooner.
- The video demos **OpenAI only**. Anthropic and Gemini are in the [provider comparison](calling-llm-apis/provider-comparison.md) as general reference, not from the video.

## 5. Structured outputs ([details](structured-outputs/README.md))

- "Respond in JSON" in the prompt is only a suggestion. The model can add markdown, change key names or add fields.
- A **Pydantic** class passed as `text_format` is a schema the server enforces. You get a typed Python object back.

## 6. Response payload ([details](openai-response-payload/response-payload.md))

- Top-level fields: `id`, `model`, `status`, echoed parameters, `usage` (your billing meter) and `output`.
- `output` is a **list** of items. Each item is a `message`, a `function_call`, or both.
- `output_text` is a shortcut that collects the text from the first output and content items.

## 7. Tool calls ([details](tool-calls/README.md))

- LLMs cannot reach live data, databases or the internet. They have a knowledge cutoff.
- A **tool** is a Python function you expose. You send its name, description and parameters, never the body.
- The model only **asks** for a call. **Your code** runs it. The model is the coordinator and your code is the executor.
- The loop:
  1. Send the question with `tools`.
  2. The model returns a `function_call` item with a name, JSON `arguments` and a `call_id`.
  3. Your code runs the function.
  4. Send back the history, the function call, and a `function_call_output` with the same `call_id`.
  5. The model writes the final answer.

```text
Question + tools ──► LLM ──► "call get_weather(city='Bangalore')"
                                        │
                         your code runs the function
                                        │
Question + call + result ──► LLM ──► final answer
```

- Agents are this same loop, repeated with more tools.

## Interview quick answers

- **What is an LLM?** A next-token prediction model that works on token IDs.
- **What is a token?** A chunk of text mapped to an integer ID. Roughly 0.75 words.
- **Why do LLMs seem to remember conversations?** The full conversation is resent on each call inside the context window.
- **What happens when the context window is full?** Older messages are ignored by the model.
- **What does temperature do?** Controls how the next token is sampled from the probability distribution.
- **Why is temperature 0 not always "best"?** It is deterministic, which suits extraction but reduces variety for creative tasks.
- **What is the risk of low max tokens?** Responses are cut off mid-sentence.
- **Zero-shot vs few-shot?** Zero-shot gives only an instruction. Few-shot adds examples to steer the output.
- **Why does chain of thought improve accuracy?** The model reasons step by step, and those tokens guide the final answer.
- **Why not just ask for JSON in the prompt?** It is only a suggestion. A Pydantic schema is enforced by the server.
- **What is in the `output` list of a response?** Messages, function calls, or both.
- **What does `stream=True` change?** Tokens arrive as they are generated. The cost is unchanged.
- **Who runs a tool?** Your code. The model only requests the call.
- **Why does a function call need a `call_id`?** It matches each output to its call when there are several.
- **Why send the whole history with a tool result?** The API is stateless, so the model needs the question, its call and the result in the same request.
- **Why are tool calls the basis of AI agents?** An agent is this loop repeated with more tools.
