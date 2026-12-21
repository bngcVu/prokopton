from pathlib import Path

import pytest

from tests.unit.helpers import SAMPLE_REPO
from verifix.tools.read_file import ReadFileTool
from verifix.tools.registry import ToolRegistry


def test_returns_numbered_lines() -> None:
    out = ReadFileTool(SAMPLE_REPO).run({"path": "src/routes/login.ts", "start_line": 5})
    assert out.splitlines()[0].startswith("5| ")


def test_caps_at_200_lines(tmp_path: Path) -> None:
    (tmp_path / "big.ts").write_text("x\n" * 500, encoding="utf-8")
    out = ReadFileTool(tmp_path).run({"path": "big.ts", "end_line": 500})
    assert "200| x" in out
    assert "201| x" not in out


def test_masks_secret() -> None:
    out = ReadFileTool(SAMPLE_REPO).run({"path": "src/lib/config.ts"})
    assert "FAKE-password" not in out
    assert "[REDACTED]" in out


@pytest.mark.parametrize(
    "input",
    [
        {"path": "../sqli.json"},
        {"path": "nope.ts"},
        {"path": "src"},
        {"path": "a\x00b"},
        {},
        {"path": "src/routes/login.ts", "start_line": "x"},
        {"path": "src/routes/login.ts", "start_line": 99},
    ],
)
def test_bad_input_is_error(input: dict[str, object]) -> None:
    registry = ToolRegistry([ReadFileTool(SAMPLE_REPO)])
    _, is_error = registry.run("read_file", input)
    assert is_error


def test_unknown_tool_is_error() -> None:
    assert ToolRegistry([]).run("rm", {})[1]
