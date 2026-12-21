"""Tìm nơi gọi một hàm JavaScript/TypeScript theo văn bản, bỏ dòng định nghĩa."""

import re
from pathlib import Path
from typing import Any

from verifix.tools.base import ToolError
from verifix.tools.search_code import MAX_RESULTS, search_lines

_IDENTIFIER = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]{0,99}")
_MODIFIERS = r"(?:(?:export|public|private|protected|static|async|override|get|set)\s+)*"


class FindCallersTool:
    name = "find_callers"

    def __init__(self, repo: Path) -> None:
        self._repo = repo

    @property
    def schema(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": (
                f"Tìm các dòng gọi một hàm, tối đa {MAX_RESULTS} dòng, bỏ dòng định nghĩa. "
                "Dùng để truy ngược tham số đến từ đâu. Tìm theo văn bản: hàm được truyền làm "
                "callback hay đổi tên khi import thì dùng search_code."
            ),
            "input_schema": {
                "type": "object",
                "properties": {"function_name": {"type": "string"}},
                "required": ["function_name"],
                "additionalProperties": False,
            },
        }

    def run(self, input: dict[str, Any]) -> str:
        name = input.get("function_name")
        if not isinstance(name, str) or not _IDENTIFIER.fullmatch(name):
            raise ToolError("cần function_name là tên hàm, không kèm đối tượng hay dấu ngoặc")
        escaped = re.escape(name)
        call = re.compile(rf"(?<![\w$]){escaped}\s*(?:<[^<>()]*>)?\(")
        definition = re.compile(
            rf"\bfunction\b\s*\*?\s*{escaped}(?![\w$])"
            rf"|\b(?:const|let|var)\s+{escaped}(?![\w$])\s*[:=]"
            # Method: `name(a, b): T {`. Không cho ngoặc lồng, để `name(x.map((y) => {` còn lại.
            rf"|^\s*{_MODIFIERS}\*?{escaped}\s*(?:<[^<>()]*>)?\([^()]*\)\s*(?::[^{{=]+)?\{{\s*$"
        )
        return search_lines(
            self._repo, lambda line: bool(call.search(line)) and not definition.search(line)
        )
