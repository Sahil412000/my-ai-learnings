"""Tool definition: describe a function to the model and see it ASK for a call.

Notes: tool-calls/tool-definition.md, tool-calls/tool-call-workflow.md
Run: python 11_tool_definition_and_call.py

Nothing is executed here. The model only asks. 12_tool_call_full_loop.py runs the function.
"""

import json

from common import MODEL, get_client, section

client = get_client()

# The tool definition: this description is all the model sees, never the function body.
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


def show(question: str) -> None:
    response = client.responses.create(model=MODEL, input=question, tools=tools)
    print(f"\nQuestion: {question}")
    for index, item in enumerate(response.output):
        print(f"output[{index}].type = {item.type}")
        if item.type == "function_call":
            print(f"  name:      {item.name}")
            print(f"  arguments: {item.arguments}  -> {json.loads(item.arguments)}")
            print(f"  call_id:   {item.call_id}")
        elif item.type == "message":
            print(f"  text: {response.output_text}")


section("1. A question that needs the tool: the model returns a function_call")
show("What is the current weather in Bangalore?")
print("\nThe model did NOT run get_weather. It only asked us to run it with these arguments.")

section("2. A question that does not need the tool: the model just answers")
show("What is 2 + 2?")
