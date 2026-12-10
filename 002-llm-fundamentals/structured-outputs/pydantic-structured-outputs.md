# Pydantic Structured Outputs

Part of [LLM Fundamentals notes](../resource.md) (video 50:35).

**Pydantic** is a Python module that lets you define the exact shape of the data you expect. Each field has a name and a type, such as `str`, `int`, `float`, `bool` or `list`.

## Define the shape

```python
from pydantic import BaseModel

class Person(BaseModel):
    name: str
    age: int
    city: str
```

## Pass it to the API

```python
response = client.responses.parse(
    model="gpt-4o",
    instructions="You are a helpful assistant.",
    input="Give me the name, age and city of a fictional person.",
    text_format=Person,
)

person = response.output_parsed    # a Person object
print(person.name, person.age, person.city)
```

What happens:

1. The OpenAI SDK converts the `Person` class into a **JSON schema**.
2. The schema is sent to OpenAI.
3. The model is **constrained at the server level** to return only data that matches the schema.
4. You get a Python object back, so you use dot notation (`person.name`), with no JSON parsing or clean-up.

The video notes that "respond in JSON" is only a suggestion. Passing a schema is a **guarantee** enforced before the response reaches your code. You will use this approach for structured outputs for the rest of the course.

## Naive vs Pydantic

| | Naive JSON prompting | Pydantic (`text_format`) |
| --- | --- | --- |
| How the shape is set | Asked for in the prompt | Defined as a class and sent as a schema |
| Enforced? | No, the model can ignore it | Yes, constrained by the server |
| Output | A string you must parse | A typed Python object |
| Clean-up needed | Often (markdown, key names) | None |

See also: [Naive JSON prompting](naive-json-prompting.md), [Response payload](../openai-response-payload/response-payload.md).
