from pathlib import Path

import pytest

from tests.unit.fakes import FakeLLMProvider
from tests.unit.helpers import FIXTURES, SAMPLE_REPO, call, submit
from verifix.cli import main
from verifix.domain.models import Trace
from verifix.tools.find_callers import FindCallersTool
from verifix.tools.registry import ToolRegistry
from verifix.tools.search_code import SearchCodeTool


def make(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return root


def search(repo: Path, **input: object) -> str:
    return SearchCodeTool(repo).run(dict(input))


def callers(repo: Path, name: str) -> str:
    return FindCallersTool(repo).run({"function_name": name})


def test_returns_path_line_and_content(tmp_path: Path) -> None:
    make(tmp_path, {"src/a.ts": "one\nconst needle = 1;\n"})
    assert search(tmp_path, pattern=r"need\w+") == "src/a.ts:2: const needle = 1;"


def test_no_match_is_not_an_error(tmp_path: Path) -> None:
    output, is_error = ToolRegistry([SearchCodeTool(tmp_path)]).run("search_code", {"pattern": "x"})
    assert not is_error and "không tìm thấy" in output


def test_caps_at_50_results(tmp_path: Path) -> None:
    make(tmp_path, {"a.ts": "hit\n" * 80})
    lines = search(tmp_path, pattern="hit").splitlines()
    assert len([line for line in lines if line.startswith("a.ts:")]) == 50
    assert "thu hẹp" in lines[-1]


@pytest.mark.parametrize(
    ("glob", "expected"),
    [
        ("*.ts", {"a.ts", "src/b.ts", "src/lib/c.ts"}),
        ("src/**/*.ts", {"src/b.ts", "src/lib/c.ts"}),
        ("**/*.ts", {"a.ts", "src/b.ts", "src/lib/c.ts"}),
        ("c.ts", {"src/lib/c.ts"}),
    ],
)
def test_glob_filters_files(tmp_path: Path, glob: str, expected: set[str]) -> None:
    make(tmp_path, {name: "hit\n" for name in ["a.ts", "src/b.ts", "src/lib/c.ts", "d.md"]})
    found = {line.split(":")[0] for line in search(tmp_path, pattern="hit", glob=glob).splitlines()}
    assert found == expected


def test_skips_dependencies_env_and_binary_files(tmp_path: Path) -> None:
    make(
        tmp_path,
        {
            "node_modules/x/i.js": "hit",
            ".git/config": "hit",
            ".env": "hit",
            ".env.local": "hit",
            "blob.bin": "hit\x00",
            "ok.ts": "hit",
        },
    )
    assert search(tmp_path, pattern="hit") == "ok.ts:1: hit"


def test_secrets_are_masked_and_cannot_be_probed(tmp_path: Path) -> None:
    make(tmp_path, {"c.ts": 'const password = "FAKE-password-123456";\n'})
    assert "[REDACTED]" in search(tmp_path, pattern="password")
    assert "FAKE" not in search(tmp_path, pattern="password")
    assert "không tìm thấy" in search(tmp_path, pattern="FAKE-password")


def test_never_leaves_the_repo(tmp_path: Path) -> None:
    make(tmp_path, {"outside/s.ts": "hit", "repo/ok.ts": "hit"})
    repo = tmp_path / "repo"
    try:
        (repo / "link.ts").symlink_to(tmp_path / "outside" / "s.ts")
        (repo / "linkdir").symlink_to(tmp_path / "outside", target_is_directory=True)
    except OSError:
        pass  # Windows không cho tạo symlink nếu thiếu quyền; vẫn kiểm tra glob bên dưới.
    assert search(repo, pattern="hit") == "ok.ts:1: hit"
    assert "không tìm thấy" in search(repo, pattern="hit", glob="../outside/*")


def test_long_lines_are_cut(tmp_path: Path) -> None:
    make(tmp_path, {"a.ts": "hit" + "x" * 5000})
    assert len(search(tmp_path, pattern="hit")) < 400


@pytest.mark.parametrize(
    "input", [{}, {"pattern": ""}, {"pattern": "("}, {"pattern": "a" * 300}, {"pattern": 1}]
)
def test_bad_search_input_is_error(tmp_path: Path, input: dict[str, object]) -> None:
    assert ToolRegistry([SearchCodeTool(tmp_path)]).run("search_code", input)[1]


def test_find_callers_skips_definitions(tmp_path: Path) -> None:
    definitions = [
        "export function run(q: string) {",
        "async function* run() {",
        "const run = (q) => q;",
        "export const run = async function (q) {",
        "  run(q: string): void {",
        "  private async run(q) {",
    ]
    calls = [
        "run(email);",
        "const rows = await db.run(email);",
        "if (run(x)) {",
        "run(items.map((x) => {",
        "run<User>(sql);",
    ]
    others = ['import { run } from "./db";', "rerun(x);", "running(x);"]
    make(tmp_path, {"a.ts": "\n".join(definitions + calls + others)})
    found = [line.split(": ", 1)[1] for line in callers(tmp_path, "run").splitlines()]
    assert found == calls


def test_find_callers_on_sample_app() -> None:
    assert "src/routes/product.ts:" in callers(SAMPLE_REPO, "query")


@pytest.mark.parametrize("name", ["", "a.b", "x(", "(a+)+"])
def test_find_callers_rejects_non_identifier(tmp_path: Path, name: str) -> None:
    registry = ToolRegistry([FindCallersTool(tmp_path)])
    assert registry.run("find_callers", {"function_name": name})[1]


def test_cli_registers_both_tools(tmp_path: Path) -> None:
    llm = FakeLLMProvider(
        [
            call("search_code", {"pattern": "query"}),
            call("find_callers", {"function_name": "query"}),
            submit(),
        ]
    )
    source = str(FIXTURES / "sqli.json")
    args = ["verify", source, "--repo", str(SAMPLE_REPO), "--out", str(tmp_path)]
    assert main(args, llm=llm) == 0
    trace = Trace.model_validate_json((tmp_path / "trace.json").read_text(encoding="utf-8"))
    assert [step.is_error for step in trace.steps] == [False, False, False]
