"""The full tool-call loop: the model decides, your code executes, the result goes back.

Notes: tool-calls/tool-call-workflow.md, tool-calls/running-a-tool-call.md
Run: python 12_tool_call_full_loop.py
     python 12_tool_call_full_loop.py Delhi     (try another city)

Flow:
  [1] your code -> LLM   question + tool definitions
  [2] LLM -> your code   "call get_weather(city=...)" with a call_id
  [3] your code          runs the function
  [4] your code -> LLM   history + function call + function_call_output (same call_id)
  [5] LLM -> you         final answer
"""

import json
import sys

from common import MODEL, get_client, section

client = get_client()
city = sys.argv[1] if len(sys.argv) > 1 else "Bangalore"


# --- The real Python function. In a real app this would call a weather API. ---
FAKE_WEATHER = {
    "Bangalore": {"temperature": 28, "condition": "sunny"},
    "Delhi": {"temperature": 35, "condition": "hazy"},
    "Mumbai": {"temperature": 31, "condition": "humid"},
}


def get_weather(city: str) -> dict:
    print(f"    [your code] running get_weather(city={city!r})")
    data = FAKE_WEATHER.get(city.title(), {"temperature": 25, "condition": "clear"})
    return {"city": city, "unit": "C", **data}


# Map tool names to real functions so we can run whatever the model asks for.
AVAILABLE_FUNCTIONS = {"get_weather": get_weather}

tools = [
    {
        "type": "function",
        "name": "get_weather",
        "description": "Gets the current weather for a given city.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "The city to get weather for"},
            },
            "required": ["city"],
        },
    }
]

messages = [{"role": "user", "content": f"What is the current weather in {city}?"}]

section("Step 1: send the question and the tool definitions")
print(f"User: {messages[0]['content']}")
response = client.responses.create(model=MODEL, input=messages, tools=tools)

section("Step 2: the model's reply (a function_call, not text)")
function_calls = [item for item in response.output if item.type == "function_call"]
if not function_calls:
    print("The model answered without calling a tool:")
    print(response.output_text)
    sys.exit()
for call in function_calls:
    print(f"The model asks for: {call.name}({call.arguments})  call_id={call.call_id}")

section("Step 3: our code runs the function(s)")
messages += response.output  # keep the model's function_call items in the history
for call in function_calls:
    arguments = json.loads(call.arguments)  # arguments arrive as a JSON string
    result = AVAILABLE_FUNCTIONS[call.name](**arguments)
    print(f"    result: {result}")

    # Step 4 (part 1): the result goes back as a function_call_output with the SAME call_id.
    messages.append(
        {
            "type": "function_call_output",
            "call_id": call.call_id,  # matches this output to the right call
            "output": json.dumps(result),  # the model reads text, not Python objects
        }
    )

section("Step 4: send the full history back to the model")
for item in messages:
    # Our own items are dicts; the model's function_call items are SDK objects.
    label = (item.get("role") or item.get("type")) if isinstance(item, dict) else item.type
    print(f"  - {label}")
final = client.responses.create(model=MODEL, input=messages, tools=tools)

section("Step 5: the final answer")
print(final.output_text)

print("\nThe model never touched get_weather. It read the tool description and asked; our code did the work.")
print("Every AI agent is this loop repeated with more tools.")
