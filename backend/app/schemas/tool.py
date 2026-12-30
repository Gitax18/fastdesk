from typing import Any

from pydantic import BaseModel


class ToolCall(BaseModel):
    """A request to run one tool. Built by plain Python, never by the LLM."""

    name: str
    args: dict[str, Any] = {}


class ToolResult(BaseModel):
    tool: str
    simulated: bool = True  # always true in FastDesk
    ok: bool
    message: str
    data: dict[str, Any] = {}
