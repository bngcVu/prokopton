from dataclasses import dataclass
from pathlib import Path

import pytest

from verifix.sources.base import InputError
from verifix.sources.semgrep_runner import SemgrepCLI


@dataclass
class FakeCompleted:
    returncode: int
    stdout: str = ""
    stderr: str = ""


def test_returns_stdout_on_success() -> None:
    cli = SemgrepCLI(run=lambda command: FakeCompleted(0, stdout='{"results": []}'))
    assert cli.scan(Path(".")) == '{"results": []}'


def test_exit_1_means_findings_not_error() -> None:
    cli = SemgrepCLI(run=lambda command: FakeCompleted(1, stdout='{"results": [1]}'))
    assert cli.scan(Path(".")) == '{"results": [1]}'


def test_other_exit_code_raises() -> None:
    cli = SemgrepCLI(run=lambda command: FakeCompleted(2, stderr="boom"))
    with pytest.raises(InputError):
        cli.scan(Path("."))


def test_missing_binary_raises() -> None:
    def run(command: list[str]) -> FakeCompleted:
        raise OSError("semgrep not found")

    with pytest.raises(InputError):
        SemgrepCLI(run=run).scan(Path("."))


def test_uses_given_config_and_repo() -> None:
    seen: dict[str, list[str]] = {}

    def run(command: list[str]) -> FakeCompleted:
        seen["command"] = command
        return FakeCompleted(0, stdout="{}")

    SemgrepCLI(config="p/custom", run=run).scan(Path("some/repo"))

    assert "p/custom" in seen["command"]
    assert seen["command"][-1] == str(Path("some/repo"))
