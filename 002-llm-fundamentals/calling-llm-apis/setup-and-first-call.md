# Setup and First Call

Part of [LLM Fundamentals notes](../resource.md) (video 34:51).

The video makes the first real API call to OpenAI, with no framework in between.

## Setup

1. **Create a project folder** (e.g. `llm-fundamentals`) and open it in your editor.
2. **Create and activate a virtual environment** in the terminal:
   - Mac: `python3 -m venv <env-name>`, then activate it with `source <env-name>/bin/activate`
   - Windows: use `python` instead of `python3`, and the Windows activate command
3. **Install the dependencies:** `pip install openai` and `pip install python-dotenv`.
4. **Get an API key:** on the OpenAI platform, go to Settings, then API keys, then create a new secret key.
5. **Store the key in a `.env` file**, not in the code.
6. **Add `.env` and the virtual environment folder to `.gitignore`** so they are never pushed to GitHub.
7. **Add credit:** the video says a minimum of $5 is needed. Without a balance, the call fails with an "insufficient balance" error.

## The first call

The code loads the environment variables, initialises the OpenAI client, and calls the Responses API:

```python
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                      # reads OPENAI_API_KEY from .env
client = OpenAI()                  # picks up the key from the environment

response = client.responses.create(
    model="gpt-4o",                # the video uses GPT-4o; newer models work the same way
    input="What is the square root of 49?",
)

print(response.output_text)        # just the text, without the metadata
```

- `client.responses.create(...)` is the simplest possible call.
- `model` picks the model. The video mentions GPT-4o, GPT-5 and GPT-5.5, and 4o mini as cheaper options.
- `input` is the user input.

## Reading the response

- The server sends JSON. The SDK turns it into a Python object.
- The raw object has a lot of metadata: ID, created-at time, metadata, instructions, model used, output, and so on.
- The answer is buried inside the output content, so use `response.output_text` to get only the text.

See also: [Conversations and usage](conversations-and-usage.md), [Streaming](streaming.md).
