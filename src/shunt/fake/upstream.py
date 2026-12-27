"""
Three pretend providers on one port (w/ chaos switch)
"""

import asyncio
import random
from collections import Counter, defaultdict

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Fake providers")


class Chaos(BaseModel):
    error_rate: float = Field(0, ge=0, le=1)
    status: int = Field(503, ge=400, le=599)
    delay_ms: int = Field(0, ge=0)


chaos: dict[str, Chaos] = defaultdict(Chaos)
calls: Counter[str] = Counter()


@app.put("/chaos/{provider}")
async def set_chaos(provider: str, settings: Chaos) -> Chaos:
    chaos[provider] = settings
    return settings


@app.get("/calls")
async def get_calls() -> dict[str, int]:
    return calls


@app.post("/{provider}/v1/chat/completions")
async def complete(provider: str, body: dict) -> JSONResponse:
    calls[provider] += 1
    current = chaos[provider]

    await asyncio.sleep(random.lognormvariate(-1.4, 0.4) + current.delay_ms / 1000)
    if random.random() < current.error_rate:
        message = f"{provider}: injected failure"
        if current.status == 400:
            message = "Invalid prompt: flagged as potentially violating our usage policy"
        error = {"message": message, "type": "chaos", "code": "chaos"}
        return JSONResponse({"error": error}, current.status)
    
    question = str(body["messages"][-1]["content"])
    reply = f"[{provider}] Answer to: {question}"
    prompt_tokens = sum(len(str(m["content"])) for m in body["messages"]) // 4
    
    return JSONResponse({
        "id": f"fake-{calls.total()}",
        "object": "chat.completion",
        "created": 0,
        "model": body["model"],
        "choices": [{"index": 0, "finish_reason": "stop",
                     "message": {"role": "assistant", "content": reply}}],
        "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": 120,
                  "total_tokens": prompt_tokens + 120},
    })