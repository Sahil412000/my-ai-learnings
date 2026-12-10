# LLM Fundamentals

**Video:** [LLM Fundamentals Crash Course for Absolute Beginners (YouTube)](https://www.youtube.com/watch?v=YHNi88FaGug)

> Notes cover the full video, **00:00 to the end (about 73:45)**.

## Topics

- [Course roadmap](course-roadmap.md) (00:00)

### [How LLMs work](how-llms-work/README.md)

1. [How an LLM works](how-llms-work/how-llm-works.md) (02:11)
2. [Tokens](how-llms-work/tokens.md) (03:40)
3. [Context window](how-llms-work/context-window.md) (08:41)
4. [Response generation: next-token prediction](how-llms-work/next-token-prediction.md) (11:25)

### [Prompting fundamentals](prompting-fundamentals/README.md)

5. [Message roles](prompting-fundamentals/message-roles.md) (15:31)
6. [System prompt](prompting-fundamentals/system-prompt.md) (16:55)
7. [User prompt](prompting-fundamentals/user-prompt.md) (17:13)
8. [Temperature](prompting-fundamentals/temperature.md) (18:59)
9. [Max tokens](prompting-fundamentals/max-tokens.md) (21:47)

### [Prompting techniques](prompting-techniques/README.md)

10. [Zero-shot prompting](prompting-techniques/zero-shot-prompting.md) (23:39)
11. [Few-shot prompting](prompting-techniques/few-shot-prompting.md) (25:42)
12. [Chain-of-thought prompting](prompting-techniques/chain-of-thought-prompting.md) (30:01)

### [Calling LLM APIs and streaming](calling-llm-apis/README.md)

13. [Setup and first call](calling-llm-apis/setup-and-first-call.md) (34:51)
14. [Conversations and usage](calling-llm-apis/conversations-and-usage.md) (41:35)
15. [Streaming](calling-llm-apis/streaming.md) (46:01)

Provider comparison (OpenAI, Anthropic, Gemini) is in [calling-llm-apis/provider-comparison.md](calling-llm-apis/provider-comparison.md). The video covers only OpenAI.

### [Structured outputs](structured-outputs/README.md)

16. [Naive JSON prompting](structured-outputs/naive-json-prompting.md) (47:14)
17. [Pydantic structured outputs](structured-outputs/pydantic-structured-outputs.md) (50:35)

### [Understanding the OpenAI response payload](openai-response-payload/README.md)

18. [Response payload](openai-response-payload/response-payload.md) (52:59)

### [Tool calls](tool-calls/README.md)

19. [Why tools?](tool-calls/why-tools.md) (58:44)
20. [Tool-call workflow](tool-calls/tool-call-workflow.md) (61:25)
21. [Tool definition](tool-calls/tool-definition.md) (63:36)
22. [Running a tool call](tool-calls/running-a-tool-call.md) (66:12)

## Run the code

Runnable Python scripts for these notes are in [code/](code/README.md). Run them in order (01 to 12) to see each idea in practice.

## Key takeaways

- LLMs work on numbers, not text. The tokenizer converts text to token IDs and back.
- Tokens drive cost, speed and limits.
- LLMs are stateless. The client resends the full conversation every call.
- The context window caps how much can be sent. Overflow means older content is dropped.
- Generation is a loop of next-token prediction, which is what makes streaming possible.
- Every LLM call is structured messages with roles: `system`, `user` and `assistant`.
- Every call involves four decisions: system prompt, user prompt, temperature and max tokens.
- Zero-shot means no examples. Be precise, because vague zero-shot prompts are just bad prompts.
- Few-shot means showing examples (about 3 to 5 is usually enough). It helps when format or accuracy matters.
- Chain of thought means having the model reason step by step first. The reasoning tokens steer the final answer.
- An API call sends `instructions` (system), `input` (user or message history), temperature and `max_output_tokens`. Usage stats show input, output and total tokens.
- The API is stateless, so multi-turn chats resend the message history on every call.
- Streaming (`stream=True`) returns tokens as they are generated. It doesn't change the cost.
- Prompting for JSON is only a suggestion. Pydantic schemas (`text_format`) are enforced by the server.
- The response `output` is a list of items: messages, function calls, or both.
- Tool calls: the model only asks for a function call. Your code runs it and sends the result back with its `call_id`. The model is the coordinator and your code is the executor.

## Further reading

- Andrej Karpathy: *Deep Dive into LLMs like ChatGPT*, recommended in the video (14:59) for the internals and maths.

## Next up

- Next: build on tool calls for AI agents (the video suggests LangChain, LangGraph and RAG next, or the production course it promotes)
