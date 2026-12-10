# Run the Code

Runnable scripts for the [LLM Fundamentals notes](../resource.md). Run them in order. Each one maps to a topic in the notes.

## Setup

```bash
cd 002-llm-fundamentals/code

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # then put your OpenAI API key in .env
```

Get a key from the OpenAI platform under Settings, then API keys. The key goes in `.env`, which is git-ignored. The API needs a credit balance (the video says a minimum of $5). These scripts make small calls, so the cost is low.

To try another model, set `OPENAI_MODEL` in `.env`. The default is `gpt-4o`, as in the video. Some newer models reject the `temperature` setting.

## Scripts

| # | Script | Topic in the notes | API key? |
| --- | --- | --- | --- |
| 01 | `01_tokens.py` | [Tokens](../how-llms-work/tokens.md) | No |
| 02 | `02_first_call.py` | [Setup and first call](../calling-llm-apis/setup-and-first-call.md) | Yes |
| 03 | `03_multi_turn_and_context.py` | [Conversations](../calling-llm-apis/conversations-and-usage.md), [Context window](../how-llms-work/context-window.md), [Message roles](../prompting-fundamentals/message-roles.md) | Yes |
| 04 | `04_system_prompt_temperature_max_tokens.py` | [System prompt](../prompting-fundamentals/system-prompt.md), [Temperature](../prompting-fundamentals/temperature.md), [Max tokens](../prompting-fundamentals/max-tokens.md), usage stats | Yes |
| 05 | `05_prompting_techniques.py` | [Zero-shot, few-shot, chain of thought](../prompting-techniques/README.md) | Yes |
| 06 | `06_streaming.py` | [Streaming](../calling-llm-apis/streaming.md) | Yes |
| 07 | `07_naive_json_prompting.py` | [Naive JSON prompting](../structured-outputs/naive-json-prompting.md) | Yes |
| 08 | `08_pydantic_structured_outputs.py` | [Pydantic structured outputs](../structured-outputs/pydantic-structured-outputs.md) | Yes |
| 09 | `09_response_payload.py` | [Response payload](../openai-response-payload/response-payload.md) | Yes |
| 10 | `10_why_tools.py` | [Why tools?](../tool-calls/why-tools.md) | Yes |
| 11 | `11_tool_definition_and_call.py` | [Tool definition](../tool-calls/tool-definition.md), [Tool-call workflow](../tool-calls/tool-call-workflow.md) | Yes |
| 12 | `12_tool_call_full_loop.py` | [Running a tool call](../tool-calls/running-a-tool-call.md) | Yes |

Run any script with, for example:

```bash
python 01_tokens.py
python 12_tool_call_full_loop.py Delhi    # this one takes a city name
```

`common.py` holds the shared client setup. You don't run it directly.

## Order and notes

- The video's code starts at the first API call. The scripts also cover the earlier prompting topics (system prompt, temperature, few-shot, chain of thought) with real calls, so they come after the API basics in scripts 02 to 04.
- `01_tokens.py` is an extra that is not code from the video. It uses the `tiktoken` library. It needs internet on first run to download tokenizer data. Its IDs and splits will differ from the illustrative ones in the notes.
- The video demos OpenAI only. There are no Anthropic or Gemini scripts.
- Model output varies between runs. Scripts 05 and 07 are the most affected, so run them a few times.

## Things to try

- 04: change the temperature, or set `max_output_tokens` below 16 to see the API reject it.
- 05: use harder tickets, or a longer maths problem, to see where zero-shot and no-chain-of-thought start to fail.
- 08: add fields to `Person` (for example `email: str`) and run again.
- 12: ask about a city that is not in `FAKE_WEATHER`, or add a second tool and see how the model picks between them.
