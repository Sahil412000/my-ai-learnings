"""Understanding the OpenAI response payload.

Notes: openai-response-payload/response-payload.md
Run: python 09_response_payload.py
"""

import json

from common import MODEL, get_client, section

client = get_client()

response = client.responses.create(
    model=MODEL,
    input="What is the square root of 49?",
)

section("1. The raw JSON payload")
print(response.to_json(indent=2))

section("2. Top-level fields")
payload = json.loads(response.to_json())
print(f"id:      {payload['id']}")
print(f"model:   {payload['model']}")
print(f"status:  {payload['status']}")
print(f"usage:   {payload['usage']['input_tokens']} in, {payload['usage']['output_tokens']} out, "
      f"{payload['usage']['total_tokens']} total (your billing meter)")
print(f"output:  a list with {len(payload['output'])} item(s)")

section("3. The output list: each item has a type")
for index, item in enumerate(response.output):
    print(f"output[{index}].type = {item.type}")
    if item.type == "message":
        for content_index, content in enumerate(item.content):
            print(f"  content[{content_index}].type = {content.type}")
            print(f"  content[{content_index}].text = {content.text!r}")
print("\nThe output is a list because one response can hold messages, tool calls, or both.")
print("See 11_tool_definition_and_call.py for a response whose output item is a function_call.")

section("4. output_text is just a shortcut")
by_hand = response.output[0].content[0].text
print(f"By hand: {by_hand!r}")
print(f"Shortcut: {response.output_text!r}")
print(f"Same text: {by_hand == response.output_text}")
