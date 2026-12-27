"""
The request Shunt accepts; OpenAI's chat format, plus required metadata
"""

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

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

