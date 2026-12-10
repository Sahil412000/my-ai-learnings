"""Pydantic structured outputs: the server enforces the schema.

Notes: structured-outputs/pydantic-structured-outputs.md
Run: python 08_pydantic_structured_outputs.py
"""

from pydantic import BaseModel

from common import MODEL, get_client, section

client = get_client()


class Person(BaseModel):
    name: str
    age: int
    city: str


section("1. A Person schema as text_format")
response = client.responses.parse(
    model=MODEL,
    instructions="You are a helpful assistant.",  # no need to say "respond in JSON"
    input="Give me the name, age and city of a fictional person.",
    text_format=Person,
)

person = response.output_parsed  # a real Person object, not a string
print(f"Type: {type(person).__name__}")
print(f"Name: {person.name}")
print(f"Age:  {person.age}  (type: {type(person.age).__name__})")
print(f"City: {person.city}")


# Bonus: schemas can be nested. Try changing the number of people or adding fields.
class People(BaseModel):
    people: list[Person]


section("2. Bonus: a list of people in one schema")
response = client.responses.parse(
    model=MODEL,
    input="Give me three fictional people from different Indian cities.",
    text_format=People,
)
for p in response.output_parsed.people:
    print(f"- {p.name}, {p.age}, {p.city}")
