"""Prompting techniques: zero-shot, few-shot and chain of thought.

Notes: prompting-techniques/
Run: python 05_prompting_techniques.py

Modern models are strong, so zero-shot and "no chain of thought" often work too.
Try harder inputs (edge-case tickets, longer maths) to see the differences.
"""

from common import MODEL, get_client, section

client = get_client()


def ask(prompt: str, **kwargs) -> str:
    return client.responses.create(model=MODEL, input=prompt, **kwargs).output_text


section("1. Zero-shot: a vague prompt vs a precise prompt")
article = (
    "A token is a chunk of text that an LLM reads and writes. The tokenizer splits text into tokens "
    "and maps each one to an integer ID. Cost, speed and the context window are all measured in tokens, "
    "and the context window limits how much text the model can see at one time."
)
print("Vague: 'Summarize this.'")
print(ask(f"Summarize this.\n\n{article}"))
print("\nPrecise: three bullet points, each under 15 words, for a non-technical audience")
print(
    ask(
        "Summarize this in three bullet points, each under 15 words, for a non-technical audience.\n\n"
        f"{article}"
    )
)

section("2. Few-shot: zero-shot vs examples in the prompt (support ticket classifier)")
INSTRUCTION = "Classify the support ticket into one of these categories: billing, technical, general."
EXAMPLES = [
    ("I was charged twice this month.", "billing"),
    ("The app crashes when I open settings.", "technical"),
    ("What are your support hours?", "general"),
    ("My invoice shows the wrong amount.", "billing"),
]


def zero_shot(ticket: str) -> str:
    return f"{INSTRUCTION} Reply with the category only.\n\nTicket: {ticket}\nCategory:"


def few_shot(ticket: str) -> str:
    shots = "\n\n".join(f"Ticket: {text}\nCategory: {label}" for text, label in EXAMPLES)
    return f"{INSTRUCTION} Reply with the category only.\n\n{shots}\n\nTicket: {ticket}\nCategory:"


tickets = [
    "I can't log into my account.",
    "How do I update my credit card?",
    "Do you have an office in Mumbai?",
]
for ticket in tickets:
    # Temperature 0 because this is classification: correctness matters, variety does not.
    print(f"\nTicket:    {ticket}")
    print(f"Zero-shot: {ask(zero_shot(ticket), temperature=0)}")
    print(f"Few-shot:  {ask(few_shot(ticket), temperature=0)}")

section("3. Chain of thought: answer directly vs think step by step")
question = (
    "A store sells apples for $1.5 each. Maya buys four apples and pays with a $10 note. "
    "She then buys two more apples. How much money does she have left?"
)
print("Without chain of thought (final answer only):")
print(ask(f"{question}\nGive only the final amount, no explanation."))
print("\nWith chain of thought ('Think step by step'):")
print(ask(f"{question}\nThink step by step."))
print("\nExpected answer: $1 (4 apples = $6, change $4, 2 more apples = $3, $4 - $3 = $1)")
