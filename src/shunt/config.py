"""
Project-wide settings; providers, cost, and who serves each request class
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
FAKE_PROVIDERS = os.getenv("SHUNT_FAKE_PROVIDERS", "1") == "1"
FAKE_URL = os.getenv("SHUNT_FAKE_URL", "http://localhost:9001")

@dataclass(frozen=True)
class Provider:
    name: str
    model: str
    input_price: float
    output_price: float
    cache_read_price: float
    cache_write_price: float

PROVIDERS = {
    p.name: p for p in [
        Provider("anthropic", "anthropic/claude-haiku-5-5", 0.10, 0.50, 0.01, 0.125),
        Provider("openai", "openai/gpt-6-luna", 0.10, 0.50, 0.01, 0.125),
        Provider("gemini", "gemini/gemini-3.5-flash-lite", 0.30, 2.50, 0.03, 0.30)
    ]
}

@dataclass(frozen=True)
class Route:
    providers: tuple[str, ...]
    timeout_s: float
    hedge_after_s: float | None = None
    deferrable: bool = False

ROUTES = {
    'support-chat': Route(('anthropic', 'openai', 'gemini'), timeout_s=20, hedge_after_s=1.5),
    "classify": Route(("openai", "gemini", "anthropic"), timeout_s=5),
    "summarize": Route(("gemini", "anthropic", "openai"), timeout_s=60, deferrable=True)
}