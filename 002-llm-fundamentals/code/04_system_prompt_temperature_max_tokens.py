"""System prompt, temperature, max tokens and usage stats.

Notes: prompting-fundamentals/ (system-prompt, temperature, max-tokens),
       calling-llm-apis/conversations-and-usage.md
Run: python 04_system_prompt_temperature_max_tokens.py
"""

from openai import BadRequestError

from common import MODEL, get_client, section

client = get_client()

section("1. Same user message, different system prompts (the `instructions` parameter)")
user_message = "Can you help me with this?"
for instructions in [
    "You are a friendly customer support agent for a software company.",
    "You are a personal fitness coach.",
]:
    response = client.responses.create(model=MODEL, instructions=instructions, input=user_message)
    print(f"\nSystem prompt: {instructions}")
    print(f"Model reply:   {response.output_text}")

section("2. A persona plus usage stats (input, output and total tokens)")
response = client.responses.create(
    model=MODEL,
    instructions="You are a helpful assistant who makes jokes.",
    input="What is the square root of 49?",
)
print(response.output_text)
usage = response.usage
print(f"\nInput tokens: {usage.input_tokens}")
print(f"Output tokens: {usage.output_tokens}")
print(f"Total tokens: {usage.total_tokens}")

section("3. Temperature: 0 is deterministic, 1 is more varied")
prompt = "Give me a one-line slogan for a coffee shop."
try:
    for temperature in (0, 1):
        print(f"\nTemperature {temperature}:")
        for run in range(1, 4):
            response = client.responses.create(model=MODEL, input=prompt, temperature=temperature)
            print(f"  run {run}: {response.output_text}")
except BadRequestError as error:
    print(f"\nThis model rejected the temperature setting: {error}")
    print("Set OPENROUTER_MODEL=openai/gpt-4o in .env to follow this step.")

section("4. max_output_tokens is a hard cap (the answer gets cut off)")
for limit in (20, 100):
    response = client.responses.create(
        model=MODEL,
        instructions="You are a helpful assistant who makes jokes.",
        input="What is the square root of 49?",
        max_output_tokens=limit,
    )
    print(f"\nmax_output_tokens={limit}")
    print(f"Reply:  {response.output_text}")
    print(f"Status: {response.status}")
    if response.incomplete_details:
        print(f"Cut off because: {response.incomplete_details.reason}")
print("\nThe API enforces a minimum of 16 for max_output_tokens.")
