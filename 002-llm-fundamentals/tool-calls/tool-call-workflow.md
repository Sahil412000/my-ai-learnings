# Tool-Call Workflow

Part of [LLM Fundamentals notes](../resource.md) (video 61:25).

Most people assume that when you give an LLM a tool, the LLM calls the function itself and reaches out to a weather API. **It does not.**

The model only **asks** for a function call. Your code does the work.

## Step by step

1. **You ask a question** that needs an external function: "What is the weather in Bangalore?" You also send the list of tools the model may request.
2. **The model decides.** It reads the question and the tool descriptions, then replies: "call `get_weather` with city = Bangalore". It does not run anything.
3. **Your code runs the function** with those arguments and gets the result.
4. **You send everything back** to the model: the original question, the tool call it made, and the result.
5. **The model writes the final answer**: "The weather in Bangalore is 28°C and sunny."

> The LLM is the **coordinator**. Your code is the **executor**.

## Diagram

```text
User: "What is the weather in Bangalore?"
   │
   ▼
[1] Your code ──► LLM          (user message + tool definitions)
   │
   ▼
[2] LLM ──► Your code          "call get_weather(city='Bangalore')"  + call_id
                                (the LLM does NOT run the function)
   │
   ▼
[3] Your code runs get_weather('Bangalore') ──► {temp: 28, condition: sunny}
   │
   ▼
[4] Your code ──► LLM          (history + function call + function_call_output with call_id)
   │
   ▼
[5] LLM ──► User               "Currently 28°C and sunny in Bangalore"
```

See also: [Why tools?](why-tools.md), [Running a tool call](running-a-tool-call.md).
