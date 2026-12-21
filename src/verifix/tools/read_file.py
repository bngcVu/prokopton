from pathlib import Path
from typing import Any

from verifix.tools.base import ToolError
from verifix.tools.files import read_masked_lines

MAX_LINES = 200
MAX_LINE_CHARS = 2000


class ReadFileTool:
    name = "read_file"

    def __init__(self, repo: Path) -> None:
        self._repo = repo

    @property
    def schema(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": (
                "Đọc một file trong repo đang quét, trả về kèm số dòng, tối đa "
                f"{MAX_LINES} dòng mỗi lần. Dùng để xem hàm được gọi hay file được import."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Đường dẫn tương đối trong repo"},
                    "start_line": {"type": "integer"},
                    "end_line": {"type": "integer"},
                },
                "required": ["path"],
                "additionalProperties": False,
            },
        }

    def run(self, input: dict[str, Any]) -> str:
        path = input.get("path")
        start = input.get("start_line") or 1
        end = input.get("end_line")
        if not isinstance(path, str) or not isinstance(start, int) or start < 1:
            raise ToolError("cần path (chuỗi) và start_line (số nguyên >= 1)")
        if end is not None and not isinstance(end, int):
            raise ToolError("end_line phải là số nguyên")
        try:
            lines = read_masked_lines(self._repo, path)
        except (OSError, ValueError) as error:
            raise ToolError(str(error)) from error
        last = min(len(lines), start + MAX_LINES - 1, len(lines) if end is None else end)
        if start > last:
            raise ToolError(f"không có dòng nào trong khoảng yêu cầu; file có {len(lines)} dòng")
        body = []
        for number in range(start, last + 1):
            line = lines[number - 1]
            if len(line) > MAX_LINE_CHARS:
                line = line[:MAX_LINE_CHARS] + " …[cắt]"
            body.append(f"{number}| {line}")
        return "\n".join(body)
