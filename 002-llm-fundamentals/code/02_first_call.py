"""Setup and first call: the simplest possible OpenAI API call.

Notes: calling-llm-apis/setup-and-first-call.md
Run: python 02_first_call.py
"""

from common import MODEL, get_client, section

client = get_client()

section("1. The simplest call")
response = client.responses.create(
    model=MODEL,
    input="What is the square root of 49?",
)

section("2. The raw response object (lots of metadata, the answer is buried inside)")
print(response)

section("3. output_text: just the text")
print(response.output_text)

# Try it: change `input` above and run the script again.
