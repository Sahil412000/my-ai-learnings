# System Prompt

Part of [LLM Fundamentals notes](../resource.md) (video 16:55).

The **system prompt** is where you, the engineer, speak to the model. The end user never writes it and usually never sees it. It is hidden and set at build time.

Think of it this way:

- **User prompt:** what someone asks
- **System prompt:** the context and rules the model uses to answer

Even when an end user types the first message, e.g. "hey, how are you", a system message is always sent behind the scenes together with it.

## Same user message, different system prompt

The user says "Can you help me with this?" in both cases:

- **System prompt:** "You are a friendly customer support agent for a software company." The model asks which software problem the user is facing.
- **System prompt:** a personal fitness coach. The model asks about the user's workout or diet goals.

Same five or six words, completely different responses. That is the power of a system prompt.

## What a system prompt defines

- Persona or character the model takes on
- What it should and shouldn't talk about
- What format it should respond in
- Rules or constraints it must follow

Almost every application you build will have a carefully crafted system prompt.

> A weak system prompt gives you a generic model. A strong system prompt gives you a product.

See also: [Message roles](message-roles.md), [User prompt](user-prompt.md).
