import json
from pathlib import Path
from typing import Any

from eval.metrics import score
from eval.run_eval import main
from tests.unit.fakes import FakeLLMProvider
from tests.unit.helpers import SAMPLE_REPO, submit
from verifix.llm.base import LLMAuthError, LLMError


def test_score_counts_uncertain_as_kept() -> None:
    labels = ["true_positive", "true_positive", "false_positive", "false_positive"]
    verdicts = ["true_positive", "false_positive", "uncertain", "false_positive"]

    result = score(labels, verdicts)

    assert (result["tp"], result["fp"], result["fn"], result["tn"]) == (1, 1, 1, 1)
    assert (result["precision"], result["recall"], result["f1"]) == (0.5, 0.5, 0.5)
    assert (result["fp_removed"], result["uncertain"]) == (0.5, 1)


def test_score_without_denominator_is_none() -> None:
    result = score(["true_positive"], ["false_positive"])
    assert result["precision"] is None
    assert result["f1"] is None


def write_inputs(tmp_path: Path, label: str = "true_positive") -> list[str]:
    scan = tmp_path / "scan.json"
    scan.write_text(json.dumps({"results": [{"extra": {"message": "m"}}]}), encoding="utf-8")
    finding: dict[str, Any] = {
        "scan": str(scan),
        "index": 0,
        "check_id": "r",
        "category": "sql_injection",
        "path": "src/routes/login.ts",
        "line": 6,
        "label": label,
        "reason": "x",
    }
    labels = tmp_path / "labels.json"
    labels.write_text(json.dumps({"findings": [finding]}), encoding="utf-8")
    return [
        "--labels",
        str(labels),
        "--repo",
        str(SAMPLE_REPO),
        "--out",
        str(tmp_path / "results.json"),
        "--traces",
        str(tmp_path / "traces"),
    ]


def saved(tmp_path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))
    return data


class Recording(FakeLLMProvider):
    tool_names: list[str]

    def complete(self, system: str, messages: Any, tools: Any) -> Any:
        self.tool_names = [tool["name"] for tool in tools]
        return super().complete(system, messages, tools)


def test_single_call_config_has_no_tools(tmp_path: Path) -> None:
    llm = Recording([submit()])

    assert main([*write_inputs(tmp_path), "--configs", "B"], llm=llm) == 0

    assert llm.tool_names == ["submit_verdict"]
    assert saved(tmp_path)["runs"]["B"][0]["verdict"] == "true_positive"


def test_agent_config_has_tools_and_writes_trace(tmp_path: Path) -> None:
    llm = Recording([submit()])

    assert main([*write_inputs(tmp_path), "--configs", "C"], llm=llm) == 0

    assert "read_file" in llm.tool_names
    assert len(list((tmp_path / "traces").rglob("*.json"))) == 1


def test_semgrep_config_needs_no_model(tmp_path: Path) -> None:
    args = [*write_inputs(tmp_path, "false_positive"), "--configs", "A"]

    assert main(args, llm=FakeLLMProvider([])) == 0

    assert saved(tmp_path)["summary"]["A"]["fp"] == 1


def test_resume_skips_finished_and_retries_errors(tmp_path: Path) -> None:
    args = [*write_inputs(tmp_path), "--configs", "C"]

    class Down(FakeLLMProvider):
        def complete(self, system: str, messages: Any, tools: Any) -> Any:
            raise LLMError("timeout")

    assert main(args, llm=Down([])) == 1
    assert saved(tmp_path)["summary"]["C"]["errors"] == 1
    assert main(args, llm=FakeLLMProvider([submit()])) == 0
    assert saved(tmp_path)["summary"]["C"]["errors"] == 0
    assert main(args, llm=FakeLLMProvider([])) == 0


def test_refuses_unlabelled_findings(tmp_path: Path) -> None:
    assert main(write_inputs(tmp_path, ""), llm=FakeLLMProvider([])) == 2


def test_auth_error_stops_the_run(tmp_path: Path) -> None:
    class Denied(FakeLLMProvider):
        def complete(self, system: str, messages: Any, tools: Any) -> Any:
            raise LLMAuthError("no key")

    assert main([*write_inputs(tmp_path), "--configs", "C"], llm=Denied([])) == 3
