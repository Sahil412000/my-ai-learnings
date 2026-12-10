"""API schemas: the shape of JSON coming in (requests) and going out (responses).

Models (models.py) describe the database table. Schemas describe the API.
Keeping them separate means the API never exposes or accepts fields by accident.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskCreate(BaseModel):
    """Body for POST /tasks. The client doesn't send id or timestamps; the database sets them."""

    title: str = Field(min_length=1, max_length=200, examples=["Buy milk"])
    description: Optional[str] = Field(default=None, examples=["2 litres, semi-skimmed"])
    done: bool = False


class TaskUpdate(BaseModel):
    """Body for PATCH /tasks/{id}. Every field is optional: send only what changes."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    done: Optional[bool] = None

    # title and done are NOT NULL in the table, so an explicit null is rejected (422).
    # Fields that are left out are never validated, so leaving them out is fine.
    @field_validator("title", "done")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("cannot be null")
        return value


class TaskRead(BaseModel):
    """What the API returns for a task."""

    # Lets Pydantic read attributes from a SQLAlchemy object (task.title), not just dict keys.
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    done: bool
    created_at: datetime
    updated_at: datetime
