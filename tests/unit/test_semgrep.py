import json
from pathlib import Path
from typing import Any

import pytest

from tests.unit.helpers import FIXTURES, SAMPLE_REPO
from verifix.sources.base import InputError
from verifix.sources.semgrep import SemgrepAdapter


def write(tmp_path: Path, path: str, line: int, cwe: str = "CWE-89: SQL Injection") -> Path:
    result: dict[str, Any] = {
        "check_id": "r",
        "path": path,
        "start": {"line": line},
        "extra": {"message": "m", "metadata": {"cwe": [cwe]}},
    }
    target = tmp_path / "f.json"
    target.write_text(json.dumps({"results": [result]}), encoding="utf-8")
    return target


def test_loads_finding() -> None:
    finding = SemgrepAdapter(SAMPLE_REPO).load(FIXTURES / "sqli.json", 0)
    assert (finding.category, finding.path, finding.line) == (
        "sql_injection",
        "src/routes/login.ts",
        6,
    )
    assert finding.rule_id and finding.message


@pytest.mark.parametrize(
    "cwe, category",
    [
        ("CWE-79: XSS", "xss"),
        ("CWE-78", "command_injection"),
        ("CWE-77", "command_injection"),
        ("CWE-943", "nosql_injection"),
        ("CWE-95: Eval Injection", "code_injection"),
        ("CWE-94", "code_injection"),
        # njsscan ghi mã CWE bằng chữ thường
        ("cwe-943", "nosql_injection"),
        ("cwe-79", "xss"),
    ],
)
def test_maps_cwe(tmp_path: Path, cwe: str, category: str) -> None:
    source = write(tmp_path, "src/routes/login.ts", 6, cwe)
    assert SemgrepAdapter(SAMPLE_REPO).load(source, 0).category == category


@pytest.mark.parametrize(
    "path, line, cwe",
    [
        ("src/routes/login.ts", 6, "CWE-798: Hard-coded Credentials"),
        ("src/routes/missing.ts", 1, "CWE-89"),
        ("src/routes/login.ts", 999, "CWE-89"),
        ("../sqli.json", 1, "CWE-89"),
    ],
)
def test_rejects_bad_input(tmp_path: Path, path: str, line: int, cwe: str) -> None:
    with pytest.raises(InputError):
        SemgrepAdapter(SAMPLE_REPO).load(write(tmp_path, path, line, cwe), 0)


def test_load_all_skips_non_a05_and_bad_entries() -> None:
    findings = SemgrepAdapter(SAMPLE_REPO).load_all(FIXTURES / "scan_two.json")
    assert [f.path for f in findings] == ["src/routes/login.ts", "src/routes/product.ts"]


def test_load_all_rejects_malformed_file(tmp_path: Path) -> None:
    source = tmp_path / "f.json"
    source.write_text("not json", encoding="utf-8")
    with pytest.raises(InputError):
        SemgrepAdapter(SAMPLE_REPO).load_all(source)


@pytest.mark.parametrize("content", ["not json", "{}", '{"results": []}', '{"results": [1]}'])
def test_rejects_malformed_file(tmp_path: Path, content: str) -> None:
    source = tmp_path / "f.json"
    source.write_text(content, encoding="utf-8")
    with pytest.raises(InputError):
        SemgrepAdapter(SAMPLE_REPO).load(source, 0)
