"""
Three pretend providers on one port (w/ chaos switch)
"""

import asyncio
import random
from collections import Counter, defaultdict

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title='Fake providers')

class Chaos(BaseModel):
    error_rate: float = Field(0, ge=0, le=1)
    status: int = Field(503, ge=400, le=599)    
    delay_ms: int = Field(0, ge=0)