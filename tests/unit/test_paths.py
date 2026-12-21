from pathlib import Path

import pytest

from verifix.tools.paths import PathOutsideRepoError, resolve_inside


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "src").mkdir(parents=True)
    (root / "src" / "a.ts").write_text("x", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("s", encoding="utf-8")
    return root


def test_accepts_path_inside_repo(repo: Path) -> None:
    assert resolve_inside(repo, "src/a.ts") == (repo / "src" / "a.ts").resolve()


@pytest.mark.parametrize("path", ["../secret.txt", "src/../../secret.txt", "/etc/passwd"])
def test_rejects_escape(repo: Path, path: str) -> None:
    with pytest.raises(PathOutsideRepoError):
        resolve_inside(repo, path)


def test_rejects_absolute_path(repo: Path) -> None:
    with pytest.raises(PathOutsideRepoError):
        resolve_inside(repo, str(repo.parent / "secret.txt"))


def test_rejects_symlink_pointing_outside(repo: Path) -> None:
    link = repo / "link.txt"
    try:
        link.symlink_to(repo.parent / "secret.txt")
    except OSError:
        pytest.skip("không có quyền tạo symlink")
    with pytest.raises(PathOutsideRepoError):
        resolve_inside(repo, "link.txt")
