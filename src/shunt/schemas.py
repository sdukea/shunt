"""
The request Shunt accepts; OpenAI's chat format, plus required metadata
"""

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

"""
Pydantic lets you describe what 'good' data (from the app) looks like, and it does the checking

class Person(BaseModel):
    name: str
    age: int


Person(name="Sam", age=30)        # works
Person(name="Sam", age="hello")   # error: age must be a whole number
Person(name="Sam")                # error: age is missing

class Person(BaseModel):
    name: str
    age: int = Field(gt=0)            # must be greater than 0
    country: str = Field("UK", min_length=2)   # "UK" if left out, at least 2 letters
"""

from shunt.config import ROUTES

NAME = r"^[a-zA-Z0-9_.:-]{1,64}$"

class Message(BaseModel):
    model_config = ConfigDict(extra="allow")
    # Extra fields in Message() are allowed

    role: Literal["system", "developer", "user", "assistant", "tool"]
    """
    user - The customer
    assistant - The AI
    system, developer - The app's instructions to the AI ('Be polite', etc.)
    tool - A result from something the AI looked up (eg. order status)
    """

    content: str | list[dict[str, Any]] | None = None

class Metadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    # Extra fields in Metadata() are forbidden - only the ones below

    tenant: str = Field(pattern=NAME)
    """
    The pattern takes in NAME; 1 through 64 characters, no spaces
    """
    feature: str = Field(pattern=NAME)
    request_id: str = Field(pattern=NAME)
    tier: str = Field("standard", pattern=NAME)
    customer_id: str | None = Field(None, pattern=NAME)
    cache: Literal["on", "off"] = "on"

class ChatRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    # Same: extra fields in ChatRequest() are also forbidden
    
    model: str
    messages: list[Message] = Field(min_length=1)
    # Field() adds rule to the ChatRequest() fields such as 'messages' here

    metadata: Metadata
    temperature: float | None = None
    max_tokens: int = Field(2048, gt=0, le=16_000)
    tools: list[dict[str, Any]] | None = None
    stream: Literal[False] = False

    @field_validator("model")
    @classmethod
    def known_route(cls, value: str) -> str:
        if value not in ROUTES:
            raise ValueError(f"unknown route {value!r}; choose one of {sorted(ROUTES)}")
        return value
    # Own custom check on 'model'
    
    def provider_params(self) -> dict[str, Any]:
        wanted = {"messages", "temperature", "max_tokens", "tools"}
        return self.model_dump(include=wanted, exclude_none=True)