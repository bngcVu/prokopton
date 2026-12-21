from typing import Any

import pytest

from tests.unit.fakes import FakeLLMProvider
from tests.unit.helpers import SAMPLE_REPO, SQLI_LINE, submit, verdict_input
from verifix.agent.evidence import check_evidence
from verifix.agent.runner import AgentRunner
from verifix.config import Config
from verifix.domain.models import Finding, Verdict
from verifix.tools.registry import ToolRegistry

GOOD = {"path": "src/routes/login.ts", "line": 6, "content": SQLI_LINE, "role": "sink"}


def verdict(**overrides: Any) -> Verdict:
    return Verdict.model_validate(verdict_input(**overrides))


def test_matching_evidence_is_kept() -> None:
    original = verdict()
    assert check_evidence(original, SAMPLE_REPO) == original


def test_masked_line_matches() -> None:
    masked = {
        "path": "src/lib/config.ts",
        "line": 2,
        "content": 'export const dbPassword = "[REDACTED]";',
        "role": "r",
    }
    assert check_evidence(verdict(evidence=[masked]), SAMPLE_REPO).verdict == "true_positive"


@pytest.mark.parametrize(
    "content",
    [SQLI_LINE.removesuffix(";"), SQLI_LINE.removesuffix(";") + ",", SQLI_LINE + "  "],
)
def test_trailing_separator_is_ignored(content: str) -> None:
    result = check_evidence(verdict(evidence=[{**GOOD, "content": content}]), SAMPLE_REPO)
    assert result.verdict == "true_positive"


@pytest.mark.parametrize(
    "bad",
    [
        {**GOOD, "line": 5},
        {**GOOD, "line": 999},
        {**GOOD, "content": "db.query(x)"},
        {**GOOD, "content": "  "},
        {**GOOD, "content": ";"},
        {**GOOD, "path": "src/nope.ts"},
        {**GOOD, "path": "../sqli.json"},
    ],
)
def test_bad_evidence_downgrades_and_is_dropped(bad: dict[str, Any]) -> None:
    result = check_evidence(verdict(evidence=[GOOD, bad]), SAMPLE_REPO)
    assert result.verdict == "uncertain"
    assert result.fix is None
    assert result.uncertain_reason
    assert [e.line for e in result.evidence] == [6]


def test_runner_checks_evidence_before_returning() -> None:
    finding = Finding(
        rule_id="r", category="sql_injection", message="m", path="src/routes/login.ts", line=6
    )
    llm = FakeLLMProvider([submit(evidence=[{**GOOD, "line": 1}])])
    runner = AgentRunner(llm, ToolRegistry([]), SAMPLE_REPO, Config())
    result = runner.investigate(finding)
    assert result.verdict == "uncertain"
    assert result.evidence == []
