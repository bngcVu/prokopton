"""Đọc một finding từ output `semgrep --json`."""

import json
import re
from pathlib import Path
from typing import Any

from verifix.domain.models import Category, Finding
from verifix.sources.base import InputError
from verifix.tools.files import read_masked_lines

_CATEGORY_BY_CWE: dict[str, Category] = {
    "89": "sql_injection",
    "79": "xss",
    "78": "command_injection",
    "77": "command_injection",
    "943": "nosql_injection",
    "95": "code_injection",
    "94": "code_injection",
}


def category_of(cwe: Any) -> Category | None:
    """Loại injection ứng với metadata `cwe` của Semgrep, None nếu không thuộc A05."""
    for entry in cwe if isinstance(cwe, list) else [cwe]:
        match = re.match(r"CWE-(\d+)", str(entry), re.IGNORECASE)
        if match and match[1] in _CATEGORY_BY_CWE:
            return _CATEGORY_BY_CWE[match[1]]
    return None


class SemgrepAdapter:
    def __init__(self, repo: Path) -> None:
        self._repo = repo

    def load(self, path: Path, index: int) -> Finding:
        try:
            results = json.loads(path.read_text(encoding="utf-8-sig"))["results"]
            if index < 0:
                raise IndexError(index)
            raw = results[index]
            extra = raw["extra"]
            file_path = str(raw["path"])
            line = int(raw["start"]["line"])
            rule_id = str(raw["check_id"])
            message = str(extra.get("message", ""))
            cwe = extra.get("metadata", {}).get("cwe")
        except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as error:
            raise InputError(f"không đọc được finding #{index} từ {path}: {error!r}") from error

        category = category_of(cwe)
        if category is None:
            raise InputError(f"finding không thuộc injection A05 (CWE: {cwe})")
        try:
            root = self._repo.resolve()
            if Path(file_path).is_absolute():
                file_path = Path(file_path).resolve().relative_to(root).as_posix()
            count = len(read_masked_lines(self._repo, file_path))
            if not 1 <= line <= count:
                raise ValueError(f"{file_path} không có dòng {line}")
            return Finding(
                rule_id=rule_id, category=category, message=message, path=file_path, line=line
            )
        except (OSError, ValueError) as error:
            raise InputError(str(error)) from error

    def load_all(self, path: Path) -> list[Finding]:
        """Mọi finding injection hợp lệ trong file; bỏ qua finding khác loại hoặc sai dữ liệu."""
        try:
            count = len(json.loads(path.read_text(encoding="utf-8-sig"))["results"])
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise InputError(f"không đọc được {path}: {error!r}") from error
        findings = []
        for index in range(count):
            try:
                findings.append(self.load(path, index))
            except InputError:
                continue
        return findings
