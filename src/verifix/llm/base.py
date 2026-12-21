from typing import Any, Protocol

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    id: str
    name: str
    input: dict[str, Any]


class LLMResponse(BaseModel):
    content: list[dict[str, Any]]
    """Nội dung gốc của model, gửi lại nguyên vẹn ở lượt sau."""
    text: str = ""
    tool_calls: list[ToolCall] = Field(default_factory=list)
    stop_reason: str
    input_tokens: int = 0
    output_tokens: int = 0


class LLMProvider(Protocol):
    def complete(
        self, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> LLMResponse: ...


class LLMError(Exception):
    """Gọi model thất bại (SDK đã tự retry)."""


class LLMAuthError(LLMError):
    """Thiếu hoặc sai thông tin đăng nhập, sai tên model: exit code 3."""
