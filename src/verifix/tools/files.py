"""Đọc file trong repo: một chỗ duy nhất để mọi nơi đánh số dòng và che secret giống nhau."""

from pathlib import Path

from verifix.preprocess.mask_secrets import is_source_code, mask_secrets
from verifix.tools.paths import resolve_inside

MAX_FILE_BYTES = 2_000_000


def read_masked_lines(repo: Path, path: str) -> list[str]:
    """Trả các dòng đã che secret. Ném ValueError hoặc OSError nếu không đọc được."""
    target = resolve_inside(repo, path)
    if not target.is_file():
        raise ValueError(f"không có file: {path}")
    if target.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(f"file quá lớn: {path}")
    text = target.read_text(encoding="utf-8", errors="replace")
    # Chỉ tách theo "\n" để số dòng khớp Semgrep (splitlines còn tách ở \x0c, \u2028).
    masked = mask_secrets(text, config_file=not is_source_code(target))
    lines = [line.rstrip("\r") for line in masked.split("\n")]
    if lines[-1] == "":
        lines.pop()
    return lines
