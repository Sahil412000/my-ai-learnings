"""Naive JSON prompting: why "respond in JSON" is not reliable enough.

Notes: structured-outputs/naive-json-prompting.md
Run: python 07_naive_json_prompting.py

The model's output varies between runs. Run it a few times to see the different failure modes.
"""

import json

from common import MODEL, get_client, section

client = get_client()
USER_INPUT = "Give me the name, age and city of a fictional person."

section("1. Plain English: the answer is a string that is hard to parse")
response = client.responses.create(
    model=MODEL,
    instructions="You are a helpful assistant.",
    input=USER_INPUT,
)
print(response.output_text)
print(f"\nType of output_text: {type(response.output_text).__name__}")

section("2. The naive fix: ask for JSON in the system prompt")
response = client.responses.create(
    model=MODEL,
    instructions="You are a helpful assistant. Respond in JSON format.",
    input=USER_INPUT,
)
raw = response.output_text
print(raw)
print(f"\nType of output_text: {type(raw).__name__}  (still a string)")

section("3. Parsing it ourselves")
try:
    data = json.loads(raw)
    print(f"json.loads worked: {data}")
except json.JSONDecodeError as error:
    print(f"json.loads failed: {error}")
    print("A common cause: the model wrapped the JSON in a markdown ```json block.")


def strip_code_fence(text: str) -> str:
    """The kind of clean-up code you end up writing with naive prompting."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


try:
    data = json.loads(strip_code_fence(raw))
    print(f"After custom clean-up: {data}")
    print("It works, but the model could still rename keys or add extra fields.")
except json.JSONDecodeError as error:
    print(f"Still failing after clean-up: {error}")

print("\nPrompting for JSON is only a suggestion. Next: 08_pydantic_structured_outputs.py enforces the shape.")
