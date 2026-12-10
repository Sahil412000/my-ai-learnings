"""Tokens: see how text is split into chunks and mapped to integer IDs.

Notes: how-llms-work/tokens.md
No API key needed. The first run downloads the tokenizer data, so it needs internet.

Run: python 01_tokens.py

The token IDs and splits you see here come from a real tokenizer, so they will not match the
illustrative IDs and splits in the notes (for example 9906 for "hello"). Different models use
different tokenizers, so the same word can split differently.
"""

import tiktoken

from common import MODEL, section

try:
    enc = tiktoken.encoding_for_model(MODEL)
except KeyError:
    enc = tiktoken.get_encoding("o200k_base")

print(f"Tokenizer encoding: {enc.name}")


def pieces(ids: list[int]) -> list[str]:
    """Show each token as text. A '�' means a character was split across tokens."""
    return [enc.decode_single_token_bytes(i).decode("utf-8", errors="replace") for i in ids]


section("1. Text -> tokens -> integer IDs")
samples = [
    "hello",
    "Hello",  # different capitalisation gives a different token
    "unhappiness",  # a longer word may split into several tokens
    '{"name": "Harish", "age": 30, "city": "Bangalore"}',  # JSON is token-hungry
]
for text in samples:
    ids = enc.encode(text)
    print(f"\nText:   {text!r}")
    print(f"Tokens: {pieces(ids)}  (count: {len(ids)})")
    print(f"IDs:    {ids}")

section("2. The reverse tokenizer: IDs -> text")
ids = enc.encode("What is gravity?")
print(f"IDs:      {ids}")
print(f"Decoded:  {enc.decode(ids)!r}")
print("The model only ever sees the integers. The reverse tokenizer turns its output IDs back into text.")

section("3. Rule of thumb: 1 token is about 0.75 English words")
paragraph = (
    "A token is a chunk of text. It can be a whole word, part of a word, or a punctuation mark. "
    "The tokenizer splits your input into tokens and maps each one to an integer ID. "
    "Everything in an LLM is measured in tokens: cost, speed and the context window."
)
words = len(paragraph.split())
tokens = len(enc.encode(paragraph))
print(f"Words: {words}, tokens: {tokens}, words per token: {words / tokens:.2f}")

section("4. Code, JSON and non-English text use more tokens")
comparisons = {
    "English": "Hello, how are you today?",
    "JSON": '{"greeting": "hello", "question": "how are you", "when": "today"}',
    "Hindi": "नमस्ते, आप आज कैसे हैं?",
}
for label, text in comparisons.items():
    n_tokens = len(enc.encode(text))
    print(f"{label:8} {len(text):3} characters -> {n_tokens:3} tokens  ({len(text) / n_tokens:.1f} characters per token)")
print("Fewer characters per token means the same text costs more.")
