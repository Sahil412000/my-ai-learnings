# Why Tools?

Part of [LLM Fundamentals notes](../resource.md) (video 58:44). Tool calls are described as the most important concept in the module, because they are the foundation of AI agents.

## The limitation

Structured outputs make the model's answer reliable, but the model is still **stuck in a box**. It can only work with what you send it. It cannot:

- check the weather right now
- query your database
- send an email
- look up a stock price

It is a text-predicting machine with a **knowledge cutoff**. It knows only the data it was trained on, and nothing after that.

## Demo: "What is the current weather in Bangalore?"

Without tools, the model replies that it is unable to provide real-time weather updates. It has no internet access and no idea what is happening now.

## The solution: tools

A **tool** is a Python function in your codebase that you expose to the LLM. You describe it to the model, and the model can ask you to run it.

Tool calling and function calling are the same thing.

See also: [Tool-call workflow](tool-call-workflow.md), [Tool definition](tool-definition.md).
