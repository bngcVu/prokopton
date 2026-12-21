"""Chạy Semgrep CLI thật trên một repo, dùng bởi `verifix scan` (research.md, mục nguồn finding)."""

import subprocess
from collections.abc import Callable
from pathlib import Path

from verifix.sources.base import InputError

_Completed = subprocess.CompletedProcess[str]
_Runner = Callable[[list[str]], _Completed]


class SemgrepCLI:
    """Semgrep trả exit code 1 khi có finding; đó không phải lỗi, chỉ exit code khác mới là lỗi."""

    def __init__(self, config: str = "p/owasp-top-ten", run: _Runner | None = None) -> None:
        self._config = config
        self._run = run or self._default_run

    @staticmethod
    def _default_run(command: list[str]) -> _Completed:
        return subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603

    def scan(self, repo: Path) -> str:
        """Trả output JSON thô của `semgrep --json`."""
        command = ["semgrep", "--config", self._config, "--json", "--quiet", str(repo)]
        try:
            result = self._run(command)
        except OSError as error:
            raise InputError(f"không chạy được semgrep: {error}") from error
        if result.returncode not in (0, 1):
            raise InputError(f"semgrep lỗi (exit {result.returncode}): {result.stderr[:500]}")
        return result.stdout
