# Provider Comparison: OpenAI, Anthropic, Gemini

Part of [LLM Fundamentals notes](../resource.md).

> **Note:** the video demos only **OpenAI**. It says it will use Anthropic in code, but the hands-on section shows only the OpenAI SDK. Gemini is not covered. This page is general reference and is **not from the video**. Check the current provider docs before you rely on exact parameter or model names.

## The same ideas, different names

| Concept | OpenAI (video) | Anthropic | Gemini |
| --- | --- | --- | --- |
| Client | `OpenAI()` | `Anthropic()` | `genai.Client()` |
| Main call | `client.responses.create(...)` | `client.messages.create(...)` | `client.models.generate_content(...)` |
| System prompt | `instructions` | `system` (top-level parameter) | `system_instruction` in the config |
| User input / history | `input` (string or list of messages) | `messages` (list of messages) | `contents` |
| Temperature | `temperature` | `temperature` | `temperature` in the config |
| Output length cap | `max_output_tokens` | `max_tokens` (required) | `max_output_tokens` in the config |
| Text of the answer | `response.output_text` | the text blocks in `response.content` | `response.text` |
| Token usage | usage fields on the response | `usage` fields on the response | `usage_metadata` |
| Streaming | `stream=True` | streaming helper or `stream=True` | streaming method (e.g. `generate_content_stream`) |

## Things to keep in mind

- **Ideas transfer:** the four decisions (system prompt, user prompt, temperature, max tokens), message history, usage tracking and streaming work the same way across providers.
- **Names differ:** learn the concept first, then look up each provider's exact parameter names.
- **Model names change:** use the current model names from each provider's docs.

See also: [Setup and first call](setup-and-first-call.md), [Streaming](streaming.md).
