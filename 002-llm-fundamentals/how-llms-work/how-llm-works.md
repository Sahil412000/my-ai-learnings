# How an LLM Works

Part of [LLM Fundamentals notes](../resource.md) (video 02:11).

An LLM is a mathematical model. It does **not** understand English or any other language. It only understands numbers.

![How an LLM works: string, tokenizer, integers, LLM, integers, reverse tokenizer, string](how-llm-works.png)

Flow of a single request:

1. You type a string, e.g. `"What is gravity?"`
2. The **tokenizer** splits the text into chunks (tokens)
3. Each token is mapped to an integer ID, so the sentence becomes an array of integers, e.g. `[3838, 374, 24128, 30]`
4. The **LLM** sees only integers, with no letters or words
5. The LLM outputs integers one at a time
6. The **reverse tokenizer** converts the integers back to text
7. You see a readable string again: `"Gravity is a force that..."`

See also: [Tokens](tokens.md), [Context window](context-window.md), [Next-token prediction](next-token-prediction.md).
