import json
from pathlib import Path
from typing import Any

import pytest

from tests.unit.fakes import FakeLLMProvider
from tests.unit.helpers import FIXTURES, SAMPLE_REPO, call, submit
from verifix.agent.runner import AgentRunner
from verifix.agent.trace import new_trace, write_trace
from verifix.cli import main
from verifix.config import Config
from verifix.domain.models import Trace
from verifix.llm.base import LLMAuthError, LLMError, LLMResponse, ToolCall
from verifix.sources.semgrep import SemgrepAdapter
from verifix.tools.read_file import ReadFileTool
from verifix.tools.registry import ToolRegistry

SECRET = "FAKE-password-123456"


def investigate(llm: Any, config: Config | None = None) -> Trace:
    finding = SemgrepAdapter(SAMPLE_REPO).load(FIXTURES / "sqli.json", 0)
    config = config or Config()
    runner = AgentRunner(llm, ToolRegistry([ReadFileTool(SAMPLE_REPO)]), SAMPLE_REPO, config)
    trace = new_trace(finding, config.model)
    runner.investigate(finding, trace)
    return trace


def read(path: str) -> LLMResponse:
    return call("read_file", {"path": path})


def test_records_steps_verdict_and_cost() -> None:
    first = read("src/lib/db.ts")
    first.text = "xem lớp db"
    first.output_tokens = 20
    trace = investigate(FakeLLMProvider([first, submit()]))

    assert trace.finding.path == "src/routes/login.ts"
    assert trace.model == Config().model
    assert [(s.index, s.tool_name) for s in trace.steps] == [
        (1, "read_file"),
        (2, "submit_verdict"),
    ]
    step = trace.steps[0]
    assert step.text == "xem lớp db"
    assert step.tool_input == {"path": "src/lib/db.ts"}
    assert step.tool_output is not None and step.tool_output.startswith("1| ")
    assert (step.input_tokens, step.output_tokens, step.is_error) == (100, 20, False)
    assert step.duration_seconds >= 0
    assert trace.verdict is not None and trace.verdict.verdict == "true_positive"
    assert trace.total_tokens == 220
    assert trace.duration_seconds >= 0
    assert trace.stop_reason == "concluded"


def test_tokens_counted_once_when_a_turn_has_two_tool_calls() -> None:
    calls = [
        ToolCall(id="a", name="read_file", input={"path": "src/lib/db.ts"}),
        ToolCall(id="b", name="read_file", input={"path": "src/lib/validate.ts"}),
    ]
    both = LLMResponse(content=[], tool_calls=calls, stop_reason="tool_use", input_tokens=100)
    trace = investigate(FakeLLMProvider([both, submit()]))
    assert [(s.index, s.input_tokens) for s in trace.steps] == [(1, 100), (1, 0), (2, 100)]


def test_secrets_never_reach_the_trace_file(tmp_path: Path) -> None:
    llm = FakeLLMProvider(
        [
            read("src/lib/config.ts"),
            submit(reasoning=f'dbPassword = "{SECRET}"', fix="bỏ sk-abcdefghijklmnop1234"),
        ]
    )
    trace = investigate(llm)
    write_trace(trace, tmp_path / "trace.json")
    saved = (tmp_path / "trace.json").read_text(encoding="utf-8")
    assert SECRET not in saved
    assert "sk-abcdefghijklmnop1234" not in saved
    assert "[REDACTED]" in saved
    Trace.model_validate_json(saved)


def test_rejected_read_outside_repo_is_recorded() -> None:
    trace = investigate(FakeLLMProvider([read("../../secret.txt"), submit()]))
    step = trace.steps[0]
    assert step.is_error
    assert step.tool_input == {"path": "../../secret.txt"}
    assert step.tool_output


def test_failure_midway_keeps_steps_and_reason() -> None:
    class FailsSecond:
        calls = 0

        def complete(self, *a: object) -> LLMResponse:
            self.calls += 1
            if self.calls == 2:
                raise LLMError("mất mạng")
            return read("src/lib/db.ts")

    trace = investigate(FailsSecond())
    assert [s.tool_name for s in trace.steps] == ["read_file", None]
    assert trace.steps[1].is_error and "mất mạng" in trace.steps[1].text
    assert trace.stop_reason == "error"
    assert trace.verdict is not None and trace.verdict.verdict == "uncertain"


def test_step_limit_is_the_stop_reason() -> None:
    trace = investigate(FakeLLMProvider([read("src/lib/db.ts")]), Config(max_steps=1))
    assert trace.stop_reason == "step_limit"
    assert len(trace.steps) == 1


def test_refusal_and_invalid_submission_are_recorded() -> None:
    bad = call("submit_verdict", {"verdict": "maybe"})
    refusal = LLMResponse(content=[], text="không làm", stop_reason="refusal")
    trace = investigate(FakeLLMProvider([bad, refusal]))
    assert trace.steps[0].is_error and trace.steps[0].tool_output
    assert trace.steps[1].text == "không làm"
    assert trace.stop_reason == "error"


def cli_args(tmp_path: Path) -> list[str]:
    source = str(FIXTURES / "sqli.json")
    return ["verify", source, "--repo", str(SAMPLE_REPO), "--out", str(tmp_path)]


def test_cli_writes_trace(tmp_path: Path) -> None:
    assert main(cli_args(tmp_path), llm=FakeLLMProvider([submit()])) == 0
    trace = Trace.model_validate_json((tmp_path / "trace.json").read_text(encoding="utf-8"))
    verdict = json.loads((tmp_path / "verdict.json").read_text(encoding="utf-8"))
    assert trace.verdict is not None and trace.verdict.verdict == verdict["verdict"]


def test_cli_keeps_trace_when_credentials_fail_midway(tmp_path: Path) -> None:
    class ExpiresSecond:
        calls = 0

        def complete(self, *a: object) -> LLMResponse:
            self.calls += 1
            if self.calls == 2:
                raise LLMAuthError("hết hạn")
            return read("src/lib/db.ts")

    assert main(cli_args(tmp_path), llm=ExpiresSecond()) == 3  # type: ignore[arg-type]
    trace = Trace.model_validate_json((tmp_path / "trace.json").read_text(encoding="utf-8"))
    assert [s.tool_name for s in trace.steps] == ["read_file"]
    assert trace.stop_reason == "error"
    assert trace.verdict is None


def test_unexpected_error_still_closes_the_trace() -> None:
    finding = SemgrepAdapter(SAMPLE_REPO).load(FIXTURES / "sqli.json", 0)
    runner = AgentRunner(FakeLLMProvider([]), ToolRegistry([]), SAMPLE_REPO, Config())
    trace = new_trace(finding, "m")
    with pytest.raises(AssertionError):
        runner.investigate(finding, trace)
    assert trace.stop_reason == "error"
