"""
The request Shunt accepts; OpenAI's chat format, plus required metadata
"""

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

from shunt.config import ROUTES

NAME = r"^[a-zA-Z0-9_.:-]{1,64}$"

class Message(BaseModel):
    model_config = ConfigDict(extra="allow")
    role: Literal["system", "developer", "user", "assistant", "tool"]
    content: str | list[dict[str, Any]] | None = None