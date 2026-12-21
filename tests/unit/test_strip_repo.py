from pathlib import Path

import pytest

from eval.strip_repo import make_clean_copy


def put(root: Path, path: str, content: bytes) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def test_removes_hint_comments_and_keeps_line_numbers(tmp_path: Path) -> None:
    source = tmp_path / "src"
    put(
        source,
        "routes/a.ts",
        b"const a = 1\r\nquery(a) // vuln-code-snippet vuln-line xChallenge\r\n"
        b"  // vuln-code-snippet hide-start\r\nconst b = '\xff' // keep me\r\n",
    )
    put(source, "views/a.html", b"<b> <!-- vuln-code-snippet neutral-line y --> </b>\n")
    put(source, "config/a.yml", b"key: 1 # vuln-code-snippet hide-line\n")
    put(source, "infra/a.tf", b"# vuln-code-snippet start z\n")

    make_clean_copy(source, tmp_path / "out")

    out = tmp_path / "out"
    assert (out / "routes/a.ts").read_bytes() == (
        b"const a = 1\r\nquery(a)\r\n\r\nconst b = '\xff' // keep me\r\n"
    )
    assert (out / "views/a.html").read_bytes() == b"<b>  </b>\n"
    assert (out / "config/a.yml").read_bytes() == b"key: 1\n"
    assert (out / "infra/a.tf").read_bytes() == b"\n"


@pytest.mark.parametrize(
    "path",
    [
        "SOLUTIONS.md",
        "data/static/codefixes/x_1.ts",
        "data/static/challenges.yml",
        "data/static/i18n/en.json",
        "test/api/loginSpec.ts",
        "cypress/e2e/login.cy.ts",
        ".git/config",
        ".ai/skills/write-tests/SKILL.md",
        "frontend/node_modules/x/index.js",
    ],
)
def test_leaves_out_answer_files(tmp_path: Path, path: str) -> None:
    put(tmp_path / "src", path, b"answer")
    put(tmp_path / "src", "routes/a.ts", b"code\n")

    make_clean_copy(tmp_path / "src", tmp_path / "out")

    assert (tmp_path / "out/routes/a.ts").exists()
    assert not (tmp_path / "out" / path).exists()


def test_refuses_to_overwrite(tmp_path: Path) -> None:
    put(tmp_path / "src", "a.ts", b"x")
    put(tmp_path / "out", "mine.txt", b"keep")

    with pytest.raises(FileExistsError):
        make_clean_copy(tmp_path / "src", tmp_path / "out")
