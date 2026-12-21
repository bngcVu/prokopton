"""Chặn mọi truy cập ra ngoài repo đang quét (constitution II)."""

from pathlib import Path


class PathOutsideRepoError(ValueError):
    pass


def resolve_inside(repo: Path, path: str) -> Path:
    """Phân giải `path` (kể cả `..` và symlink) và bảo đảm nó nằm trong `repo`."""
    root = repo.resolve()
    if Path(path).anchor:
        raise PathOutsideRepoError(f"chỉ nhận đường dẫn tương đối: {path}")
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise PathOutsideRepoError(f"đường dẫn nằm ngoài repo: {path}")
    return target
