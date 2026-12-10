"""Multi-turn conversations: the API is stateless, so YOU resend the history.

Notes: calling-llm-apis/conversations-and-usage.md, how-llms-work/context-window.md,
       prompting-fundamentals/message-roles.md
Run: python 03_multi_turn_and_context.py
"""

from common import MODEL, get_client, section

client = get_client()

section("1. Without history: the model has no memory of earlier calls")
response = client.responses.create(model=MODEL, input="What is my name?")
print(response.output_text)

section("2. With history: send earlier turns using roles")
history = [
    {"role": "user", "content": "My name is Harish."},
    {"role": "assistant", "content": "Nice to meet you, Harish."},
    {"role": "user", "content": "What is my name?"},
]
response = client.responses.create(model=MODEL, input=history)
print(response.output_text)

section("3. A chat loop: the history grows, so input tokens grow every turn")
chat: list[dict] = []
for user_message in [
    "My name is Harish.",
    "I live in Bangalore.",
    "What is my name, and where do I live?",
]:
    chat.append({"role": "user", "content": user_message})
    response = client.responses.create(model=MODEL, input=chat)
    answer = response.output_text
    chat.append({"role": "assistant", "content": answer})
    print(f"\nUser:   {user_message}")
    print(f"Model:  {answer}")
    print(f"Input tokens sent this turn: {response.usage.input_tokens}")

print("\nThe 'memory' is just this list of messages, sent again on every call.")
print("When it gets too long for the context window, older messages must be dropped or summarised.")
