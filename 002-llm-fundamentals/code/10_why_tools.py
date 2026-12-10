"""Why tools? Without them the model is stuck in a box.

Notes: tool-calls/why-tools.md
Run: python 10_why_tools.py
"""

from common import MODEL, get_client, section

client = get_client()

section("Asking for live data without any tools")
response = client.responses.create(
    model=MODEL,
    input="What is the current weather in Bangalore?",
)
print(response.output_text)

print("\nThe model has a knowledge cutoff and no internet access, so it cannot know the weather right now.")
print("Next: 11_tool_definition_and_call.py gives it a tool.")
