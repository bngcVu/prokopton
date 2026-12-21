from pathlib import Path
from typing import Protocol

from verifix.domain.models import Finding


class FindingSource(Protocol):
    def load(self, path: Path, index: int) -> Finding: ...


class InputError(ValueError):
    """Đầu vào sai: exit code 2 (contracts/cli.md)."""
