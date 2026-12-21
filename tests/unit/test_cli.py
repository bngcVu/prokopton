import json
from pathlib import Path

from tests.unit.fakes import FakeLLMProvider
from tests.unit.helpers import FIXTURES, SAMPLE_REPO, submit
from verifix.cli import main
from verifix.llm.base import LLMAuthError
from verifix.sources.semgrep_runner import SemgrepCLI


def args(tmp_path: Path, source: Path, repo: Path = SAMPLE_REPO) -> list[str]:
    return ["verify", str(source), "--repo", str(repo), "--out", str(tmp_path / "out")]


def test_success(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    code = main(args(tmp_path, FIXTURES / "sqli.json"), llm=FakeLLMProvider([submit()]))
    assert code == 0
    printed = json.loads(capsys.readouterr().out)
    saved = json.loads((tmp_path / "out" / "verdict.json").read_text(encoding="utf-8"))
    assert printed == saved
    assert saved["verdict"] == "true_positive"


def test_bad_input_exits_2(tmp_path: Path) -> None:
    assert main(args(tmp_path, tmp_path / "none.json"), llm=FakeLLMProvider([])) == 2
    source = FIXTURES / "sqli.json"
    assert main(args(tmp_path, source, repo=tmp_path / "x"), llm=FakeLLMProvider([])) == 2


def test_missing_credentials_exits_3(tmp_path: Path) -> None:
    class NoAuth:
        def complete(self, *a: object) -> None:
            raise LLMAuthError("chưa đăng nhập")

    assert main(args(tmp_path, FIXTURES / "sqli.json"), llm=NoAuth()) == 3  # type: ignore[arg-type]


def test_bad_config_exits_3(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setenv("VERIFIX_MAX_STEPS", "99")
    assert main(args(tmp_path, FIXTURES / "sqli.json"), llm=FakeLLMProvider([])) == 3


def scan_args(tmp_path: Path, repo: Path = SAMPLE_REPO) -> list[str]:
    return [
        "scan",
        str(repo),
        "--findings",
        str(FIXTURES / "scan_two.json"),
        "--out",
        str(tmp_path / "out"),
    ]


def submit_twice() -> list[object]:
    return [submit(), submit(verdict="false_positive", reasoning="id đã ép kiểu số")]


def test_scan_writes_report_for_every_a05_finding(tmp_path: Path) -> None:
    code = main(scan_args(tmp_path), llm=FakeLLMProvider(submit_twice()))

    assert code == 0
    report = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))
    assert report["summary"] == {"true_positive": 1, "false_positive": 1, "uncertain": 0}
    assert [f["finding"]["path"] for f in report["findings"]] == [
        "src/routes/login.ts",
        "src/routes/product.ts",
    ]
    markdown = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert "src/routes/login.ts:6" in markdown
    assert len(list((tmp_path / "out" / "traces").glob("*.json"))) == 2


def test_scan_bad_repo_exits_2(tmp_path: Path) -> None:
    code = main(scan_args(tmp_path, repo=tmp_path / "none"), llm=FakeLLMProvider([]))
    assert code == 2


def test_scan_bad_findings_file_exits_2(tmp_path: Path) -> None:
    args = [
        "scan",
        str(SAMPLE_REPO),
        "--findings",
        str(tmp_path / "none.json"),
        "--out",
        str(tmp_path / "out"),
    ]
    assert main(args, llm=FakeLLMProvider([])) == 2


def test_scan_missing_credentials_exits_3(tmp_path: Path) -> None:
    class NoAuth:
        def complete(self, *a: object) -> None:
            raise LLMAuthError("chưa đăng nhập")

    assert main(scan_args(tmp_path), llm=NoAuth()) == 3  # type: ignore[arg-type]


def test_scan_runs_semgrep_when_no_findings_file_given(tmp_path: Path) -> None:
    class Fake(SemgrepCLI):
        def scan(self, repo: Path) -> str:  # type: ignore[override]
            return (FIXTURES / "scan_two.json").read_text(encoding="utf-8")

    args = ["scan", str(SAMPLE_REPO), "--out", str(tmp_path / "out")]
    code = main(args, llm=FakeLLMProvider(submit_twice()), semgrep=Fake())

    assert code == 0
    assert (tmp_path / "out" / "semgrep.json").exists()
