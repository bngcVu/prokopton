from typing import Any, Protocol


class ToolError(Exception):
    """Lỗi tool trả về cho model dưới dạng kết quả có `is_error`."""


class Tool(Protocol):
    """Tool chỉ đọc (constitution I)."""

    @property
    def name(self) -> str: ...

    @property
    def schema(self) -> dict[str, Any]: ...

    def run(self, input: dict[str, Any]) -> str: ...
