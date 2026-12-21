"""Tạo bản sao repo cho eval: bỏ những gì chỉ sẵn đáp án, giữ nguyên số dòng.

Chạy: uv run python -m eval.strip_repo ../juice-shop ../juice-shop-eval
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

# Thư mục bỏ ở bất kỳ cấp nào: phụ thuộc, bản build, đáp án mẫu và test có sẵn payload
SKIP_NAMES = {".git", "node_modules", "dist", "build", "test", "cypress", "rsn", "codefixes"}
# Cấu hình cho trợ lý AI, có mô tả lỗ hổng và cách kiểm thử
SKIP_NAMES |= {".ai", ".claude", ".cursor", ".junie", ".continue", ".codeium", "AGENTS.md"}
# Tài liệu lời giải và mô tả thử thách
SKIP_PATHS = {
    "SOLUTIONS.md",
    "REFERENCES.md",
    "HALL_OF_FAME.md",
    "threat-model.json",
    "data/static/challenges.yml",
    "data/static/i18n",
}
CODE_SUFFIXES = {".ts", ".js", ".html", ".hbs", ".pug", ".yml", ".yaml", ".sol", ".tf"}
# Xử lý trên bytes để không làm hỏng file không phải UTF-8
HINTS = (
    re.compile(rb"<!--[ \t]*vuln-code-snippet.*?-->"),
    re.compile(rb"/\*[ \t]*vuln-code-snippet.*?\*/"),
    re.compile(rb"[ \t]*(?://-?|#)[ \t]*vuln-code-snippet[^\r\n]*"),
)


def strip_hints(content: bytes) -> bytes:
    for pattern in HINTS:
        content = pattern.sub(b"", content)
    return content


def make_clean_copy(source: Path, target: Path) -> int:
    """Trả số file đã sửa. Không ghi đè thư mục đang có."""
    source, target = source.resolve(), target.resolve()
    if not source.is_dir():
        raise NotADirectoryError(f"không có thư mục: {source}")
    if target == source or source in target.parents:
        raise ValueError("thư mục đích phải nằm ngoài repo nguồn")
    if target.exists():
        raise FileExistsError(f"đã có {target}, xóa nó trước nếu muốn tạo lại")

    def ignored(directory: str, names: list[str]) -> set[str]:
        here = Path(directory)
        return {
            name
            for name in names
            if name in SKIP_NAMES
            or (here / name).relative_to(source).as_posix() in SKIP_PATHS
            or (here / name).is_symlink()
        }

    shutil.copytree(source, target, ignore=ignored)
    changed = 0
    for path in target.rglob("*"):
        if path.is_file() and path.suffix in CODE_SUFFIXES:
            content = path.read_bytes()
            stripped = strip_hints(content)
            if stripped != content:
                path.write_bytes(stripped)
                changed += 1
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="eval.strip_repo")
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    try:
        changed = make_clean_copy(args.source, args.target)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(f"Đã tạo {args.target}, xóa comment gợi ý ở {changed} file.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main())
