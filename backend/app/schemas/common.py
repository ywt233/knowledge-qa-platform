"""通用响应 Schema"""
from typing import Any, Optional
from pydantic import BaseModel


class APIResponse(BaseModel):
    code: int = 200
    data: Any = None
    message: str = "ok"
