from collections.abc import Iterable
from typing import Any

from verifix.tools.base import Tool, ToolError


class ToolRegistry:
    def __init__(self, tools: Iterable[Tool]) -> None:
        self._tools = {tool.name: tool for tool in tools}

    def schemas(self) -> list[dict[str, Any]]:
        return [tool.schema for tool in self._tools.values()]

    def run(self, name: str, input: dict[str, Any]) -> tuple[str, bool]:
        """Trả (nội dung, is_error)."""
        tool = self._tools.get(name)
        if tool is None:
            return f"không có tool {name}", True
        try:
            return tool.run(input), False
        except ToolError as error:
            return str(error), True
