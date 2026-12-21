import json
from pathlib import Path

from tests.unit.fakes import FakeLLMProvider
from tests.unit.helpers import FIXTURES, SAMPLE_REPO, submit
from verifix.cli import main
from verifix.llm.base import LLMAuthError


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
