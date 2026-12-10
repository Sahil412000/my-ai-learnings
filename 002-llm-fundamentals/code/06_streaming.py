"""Streaming: get tokens as they are generated with stream=True.

Notes: calling-llm-apis/streaming.md
Run: python 06_streaming.py
"""

import time

from common import MODEL, get_client, section

client = get_client()
PROMPT = "Explain what a token is in an LLM in about 120 words."

section("1. Without streaming: wait for the whole answer")
start = time.perf_counter()
response = client.responses.create(model=MODEL, input=PROMPT)
elapsed = time.perf_counter() - start
print(response.output_text)
print(f"\nNothing appeared for {elapsed:.2f}s, then the full answer arrived at once.")

section("2. With streaming: tokens arrive one by one")
start = time.perf_counter()
first_token_after = None
usage = None

# With stream=True you get a generator of events instead of one response object.
stream = client.responses.create(model=MODEL, input=PROMPT, stream=True)
for event in stream:
    if event.type == "response.output_text.delta":
        if first_token_after is None:
            first_token_after = time.perf_counter() - start
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        usage = event.response.usage
total = time.perf_counter() - start

print(f"\n\nFirst token after {first_token_after:.2f}s, full answer after {total:.2f}s.")
if usage:
    print(f"Tokens used: {usage.input_tokens} in, {usage.output_tokens} out (streaming does not change the cost).")
