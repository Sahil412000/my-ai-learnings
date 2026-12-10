# 8. Classes, Dataclasses and Pydantic

Part of [Python for AI Development](resource.md).

Why it matters: SDK responses are objects, Pydantic models define structured outputs and tool arguments, and you'll often wrap a chat session or agent in a class.

## Classes

A class bundles data (attributes) with functions that use it (methods).

```python
class ChatSession:
    def __init__(self, system_prompt: str, max_messages: int = 20):
        # __init__ runs when you create an instance; self is that instance
        self.system_prompt = system_prompt
        self.max_messages = max_messages
        self.history = []

    def add(self, role: str, content: str) -> None:
        self.history.append({"role": role, "content": content})
        self.history = self.history[-self.max_messages:]

    def messages(self) -> list:
        return [{"role": "system", "content": self.system_prompt}] + self.history

    def __repr__(self) -> str:
        # what print() and the REPL show
        return f"ChatSession({len(self.history)} messages)"


chat = ChatSession("You are helpful.")     # create an instance
chat.add("user", "Hi")                      # call a method
chat.history                                # read an attribute
print(chat)                                 # ChatSession(1 messages)
```

- Every method takes `self` first. You don't pass it: `chat.add(...)` passes `chat` as `self` for you.
- Each instance has its own data: two `ChatSession` objects have separate histories.

### Inheritance

A subclass reuses a parent class and changes or adds parts:

```python
class Tool:
    name = "base"
    def run(self, **kwargs) -> str:
        raise NotImplementedError

class WeatherTool(Tool):
    name = "get_weather"
    def run(self, city: str) -> str:
        return f"Sunny in {city}"

tools = {t.name: t for t in [WeatherTool()]}
tools["get_weather"].run(city="Delhi")
```

Frameworks (LangChain, LlamaIndex) use this a lot: you subclass their base classes.

### @property

A method you read like an attribute:

```python
class Usage:
    def __init__(self, input_tokens, output_tokens):
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens

    @property
    def total(self):
        return self.input_tokens + self.output_tokens

Usage(100, 20).total     # 120, no ()
```

## Dataclasses

For classes that mainly hold data, `@dataclass` writes `__init__`, `__repr__` and `==` for you:

```python
from dataclasses import dataclass, field

@dataclass
class Document:
    id: str
    text: str
    metadata: dict = field(default_factory=dict)   # safe mutable default
    score: float = 0.0

doc = Document(id="d1", text="Refunds take 5 days.")
doc                      # Document(id='d1', text='Refunds take 5 days.', metadata={}, score=0.0)
doc.score = 0.92
```

Dataclasses **don't validate**: `Document(id=1, text=None)` is accepted.

## Pydantic

`pip install pydantic`. Like a dataclass, but it **validates and converts** data. Use it at boundaries: data from an LLM, an API, a file or a user.

```python
from typing import List, Optional
from pydantic import BaseModel, Field, ValidationError

class Ticket(BaseModel):
    category: str = Field(description="billing, technical or general")
    priority: int = Field(ge=1, le=5, description="1 = low, 5 = urgent")
    summary: str
    tags: List[str] = []
    customer_email: Optional[str] = None

t = Ticket(category="billing", priority="3", summary="Charged twice")
t.priority                  # 3   -> the string "3" was converted to int
Ticket(category="x", priority=9, summary="s")   # ValidationError: priority must be <= 5
```

### The methods you'll use most

```python
t.model_dump()                       # -> dict
t.model_dump_json()                  # -> JSON string
Ticket.model_validate({"category": "billing", "priority": 2, "summary": "s"})   # dict -> Ticket
Ticket.model_validate_json('{"category": "billing", "priority": 2, "summary": "s"}')  # JSON -> Ticket
Ticket.model_json_schema()           # -> JSON Schema dict
```

`model_json_schema()` is the key one for AI: it produces the JSON Schema that structured outputs and tool definitions use. You write a Python class instead of writing schema dicts by hand.

### Validating LLM output yourself

```python
reply = '{"category": "billing", "priority": 7, "summary": "Refund"}'
try:
    ticket = Ticket.model_validate_json(reply)
except ValidationError as e:
    print(e)        # explains which field failed and why; you can send this back to the model to fix
```

### Nested models

```python
class Person(BaseModel):
    name: str
    age: int

class Team(BaseModel):
    name: str
    members: List[Person]
```

### Restricting values

```python
from typing import Literal

class Classification(BaseModel):
    label: Literal["billing", "technical", "general"]
    confidence: float = Field(ge=0, le=1)
```

`Literal` makes the model choose from fixed values: the structured-output equivalent of an enum.

## Which to use

| Use | When |
|---|---|
| dict | quick, temporary data; JSON payloads |
| `@dataclass` | your own internal data with fixed fields |
| Pydantic `BaseModel` | data from outside (LLM, API, user) that must be checked; structured outputs; tool schemas |
| class | data plus behaviour (a session, a client wrapper, an agent) |

**In 002:** `class Person(BaseModel)` and nested `People` in [08_pydantic_structured_outputs.py](../002-llm-fundamentals/code/08_pydantic_structured_outputs.py). SDK objects like `response.usage.input_tokens` in [09_response_payload.py](../002-llm-fundamentals/code/09_response_payload.py) are class instances read with dot access.

## Common mistakes

- Forgetting `self` in a method definition, or `self.` when using an attribute.
- Mutable class-level defaults (`history = []` directly in the class body) are shared by all instances. Set them in `__init__`, or use `field(default_factory=list)`.
- Pydantic on Python 3.9: write `Optional[str]` and `List[str]`, not `str | None` **(3.10+)**.

## Try it

Print `Ticket.model_json_schema()` and compare it with the hand-written tool `parameters` dict in [002's 11_tool_definition_and_call.py](../002-llm-fundamentals/code/11_tool_definition_and_call.py).
