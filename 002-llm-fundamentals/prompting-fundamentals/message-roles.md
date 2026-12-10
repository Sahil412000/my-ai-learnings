# Message Roles (Anatomy of a Prompt)

Part of [LLM Fundamentals notes](../resource.md) (video 15:31).

When you type into ChatGPT or Claude, it feels like a simple text box. Under the hood, every LLM call is made up of **structured messages**. Each message has a **role** and **content**.

There are three roles:

| Role | Meaning |
| --- | --- |
| `system` | Instructions to the model: behaviour, persona, rules |
| `user` | The user's input |
| `assistant` | The model's response |

The API payload is a list of message objects, each with a `role` and a `content` property. Illustrative shape (not the exact payload from the video):

```json
{
  "messages": [
    { "role": "system", "content": "You are a friendly customer support agent for a software company." },
    { "role": "user", "content": "Can you help me with this?" },
    { "role": "assistant", "content": "Sure! What software problem are you facing?" }
  ]
}
```

See also: [System prompt](system-prompt.md), [User prompt](user-prompt.md).
