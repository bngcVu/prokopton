"""Tìm theo regex trong repo đang quét (research.md: Python thuần, không chạy tiến trình ngoài)."""

import os
import re
from collections.abc import Callable, Iterator
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

from verifix.tools.base import ToolError
from verifix.tools.files import read_masked_lines

MAX_RESULTS = 50
MAX_PATTERN_CHARS = 200
MAX_MATCH_CHARS = 2000
MAX_SHOWN_CHARS = 300
# Thư mục phụ thuộc, sản phẩm build và dữ liệu của git: nhiều và không phải code của repo.
_SKIP_DIRS = {".git", ".venv", "__pycache__", "build", "dist", "node_modules", "verifix-out"}


def _glob_matches(path: str, glob: str) -> bool:
    if "/" not in glob:
        return fnmatchcase(path.rsplit("/", 1)[-1], glob)
    # `**/` được phép khớp cả trường hợp không có thư mục nào ở giữa.
    return fnmatchcase(path, glob) or fnmatchcase(path, glob.replace("**/", ""))


def _files(repo: Path, glob: str | None) -> Iterator[str]:
    """Đường dẫn tương đối của các file trong repo, theo thứ tự ổn định."""
    for directory, subdirs, names in os.walk(repo):  # không đi theo symlink tới thư mục
        subdirs[:] = sorted(name for name in subdirs if name not in _SKIP_DIRS)
        for name in sorted(names):
            # .env thường chứa secret không đặt trong dấu nháy, regex che secret không nhận ra.
            if name.startswith(".env"):
                continue
            path = (Path(directory) / name).relative_to(repo).as_posix()
            if glob is None or _glob_matches(path, glob):
                yield path


def search_lines(repo: Path, matches: Callable[[str], bool], glob: str | None = None) -> str:
    """Trả tối đa 50 dòng `path:line: nội dung` thỏa `matches`, tìm trên nội dung đã che secret."""
    found: list[str] = []
    for path in _files(repo, glob):
        try:
            lines = read_masked_lines(repo, path)  # chặn cả symlink trỏ ra ngoài repo
        except (OSError, ValueError):
            continue
        if any("\x00" in line for line in lines):
            continue
        for number, line in enumerate(lines, start=1):
            if not matches(line[:MAX_MATCH_CHARS]):
                continue
            if len(found) == MAX_RESULTS:
                found.append(f"…còn kết quả khác, chỉ hiện {MAX_RESULTS}; hãy thu hẹp tìm kiếm")
                return "\n".join(found)
            shown = line.strip()
            if len(shown) > MAX_SHOWN_CHARS:
                shown = shown[:MAX_SHOWN_CHARS] + " …[cắt]"
            found.append(f"{path}:{number}: {shown}")
    return "\n".join(found) or "không tìm thấy kết quả nào"


class SearchCodeTool:
    name = "search_code"

    def __init__(self, repo: Path) -> None:
        self._repo = repo

    @property
    def schema(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": (
                "Tìm theo regex trong mọi file của repo đang quét, trả về tối đa "
                f"{MAX_RESULTS} dòng dạng path:line: nội dung. Dùng để tìm định nghĩa hàm, "
                "middleware hay nơi một biến được dùng."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Regex kiểu Python"},
                    "glob": {"type": "string", "description": "Lọc file, ví dụ src/**/*.ts"},
                },
                "required": ["pattern"],
                "additionalProperties": False,
            },
        }

    def run(self, input: dict[str, Any]) -> str:
        pattern = input.get("pattern")
        glob = input.get("glob")
        if not isinstance(pattern, str) or not 0 < len(pattern) <= MAX_PATTERN_CHARS:
            raise ToolError(f"cần pattern là chuỗi từ 1 đến {MAX_PATTERN_CHARS} ký tự")
        if glob is not None and not isinstance(glob, str):
            raise ToolError("glob phải là chuỗi")
        try:
            regex = re.compile(pattern)
        except (re.error, RecursionError) as error:
            raise ToolError(f"regex không hợp lệ: {error}") from error
        return search_lines(self._repo, lambda line: regex.search(line) is not None, glob)
