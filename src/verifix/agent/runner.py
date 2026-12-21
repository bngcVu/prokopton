"""Vòng lặp ReAct cho một finding.

Lịch sử messages chỉ được nối thêm, không sửa lại: model yêu cầu các thinking block được
gửi lại nguyên vẹn trong đúng cuộc hội thoại đã sinh ra chúng.
"""

import re
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from verifix.agent.evidence import check_evidence
from verifix.agent.state import InvestigationState, Status
from verifix.config import Config
from verifix.domain.models import Finding, Verdict
from verifix.llm.base import LLMAuthError, LLMError, LLMProvider, ToolCall
from verifix.preprocess.mask_secrets import mask_secrets
from verifix.tools.files import read_masked_lines
from verifix.tools.registry import ToolRegistry

SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "a05_injection.md").read_text(encoding="utf-8")
SUBMIT = "submit_verdict"
SNIPPET_RADIUS = 15
LAST_STEP_NOTE = "Đây là lượt cuối. Hãy gọi submit_verdict ngay với những gì bạn đã có."
NUDGE_NOTE = "Hãy dùng tool để đọc thêm, hoặc nộp kết luận bằng submit_verdict."

_NULLABLE_STRING = {"anyOf": [{"type": "string"}, {"type": "null"}]}
_EVIDENCE_SCHEMA = {
    "type": "object",
    "properties": {
        "path": {"type": "string"},
        "line": {"type": "integer"},
        "content": {"type": "string"},
        "role": {"type": "string"},
    },
    "required": ["path", "line", "content", "role"],
    "additionalProperties": False,
}
SUBMIT_TOOL: dict[str, Any] = {
    "name": SUBMIT,
    "description": "Nộp kết luận cuối cùng cho finding.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "verdict": {
                "type": "string",
                "enum": ["true_positive", "false_positive", "uncertain"],
            },
            "confidence": {"type": "number", "description": "Từ 0 đến 1"},
            "reasoning": {"type": "string"},
            "evidence": {"type": "array", "items": _EVIDENCE_SCHEMA},
            "fix": _NULLABLE_STRING,
            "uncertain_reason": _NULLABLE_STRING,
        },
        "required": [
            "verdict",
            "confidence",
            "reasoning",
            "evidence",
            "fix",
            "uncertain_reason",
        ],
        "additionalProperties": False,
    },
}


def wrap_data(source: str, content: str) -> str:
    """Bọc dữ liệu không tin cậy; nội dung không thể tự đóng hay mở khối."""
    safe = re.sub(r"<(?=/?\s*repo_data)", "&lt;", mask_secrets(content), flags=re.IGNORECASE)
    name = re.sub(r'["<>\r\n]', "_", source)
    return f'<repo_data path="{name}">\n{safe}\n</repo_data>'


def _text(text: str) -> dict[str, Any]:
    return {"type": "text", "text": text}


class AgentRunner:
    def __init__(
        self, llm: LLMProvider, registry: ToolRegistry, repo: Path, config: Config
    ) -> None:
        self._llm = llm
        self._registry = registry
        self._repo = repo
        self._config = config

    def investigate(self, finding: Finding) -> Verdict:
        state = InvestigationState(self._config.max_steps, self._config.token_budget)
        tools = [*self._registry.schemas(), SUBMIT_TOOL]
        content = [_text(self._describe(finding))]
        if state.next_step_is_last:
            content.append(_text(LAST_STEP_NOTE))
        messages: list[dict[str, Any]] = [{"role": "user", "content": content}]

        while state.step < state.max_steps:
            state.step += 1
            try:
                response = self._llm.complete(SYSTEM_PROMPT, messages, tools)
            except LLMAuthError:
                raise
            except LLMError as error:
                return self._give_up(state, "error", f"lỗi gọi model: {error}")
            state.tokens += response.input_tokens + response.output_tokens
            if response.stop_reason in ("refusal", "max_tokens"):
                return self._give_up(state, "error", f"model dừng vì {response.stop_reason}")
            messages.append({"role": "assistant", "content": response.content})

            results: list[dict[str, Any]] = []
            for tool_call in response.tool_calls:
                if tool_call.name != SUBMIT:
                    results.append(self._run_tool(tool_call))
                    continue
                try:
                    verdict = Verdict.model_validate(tool_call.input)
                except ValidationError as error:
                    state.invalid_submissions += 1
                    if state.invalid_submissions > 1:
                        return self._give_up(state, "error", "submit_verdict sai định dạng 2 lần")
                    results.append(self._result(tool_call, f"Sai định dạng: {error}", True))
                    continue
                state.status = "concluded"
                return self._finalize(verdict)

            if state.over_budget:
                return self._give_up(state, "token_limit", "hết ngân sách token")
            if not results:
                results.append(_text(NUDGE_NOTE))
            if state.next_step_is_last:
                results.append(_text(LAST_STEP_NOTE))
            messages.append({"role": "user", "content": results})

        return self._give_up(state, "step_limit", f"hết {state.max_steps} bước")

    def _describe(self, finding: Finding) -> str:
        lines = read_masked_lines(self._repo, finding.path)
        start = max(1, finding.line - SNIPPET_RADIUS)
        end = min(len(lines), finding.line + SNIPPET_RADIUS)
        snippet = "\n".join(f"{n}| {lines[n - 1]}" for n in range(start, end + 1))
        return (
            f"Cảnh báo cần thẩm định: {finding.category} tại dòng {finding.line}.\n\n"
            + wrap_data("semgrep", f"rule: {finding.rule_id}\n{finding.message}")
            + "\n\n"
            + wrap_data(finding.path, snippet)
        )

    def _run_tool(self, tool_call: ToolCall) -> dict[str, Any]:
        output, is_error = self._registry.run(tool_call.name, tool_call.input)
        source = str(tool_call.input.get("path", tool_call.name))
        return self._result(tool_call, wrap_data(source, output), is_error)

    def _result(self, tool_call: ToolCall, content: str, is_error: bool) -> dict[str, Any]:
        return {
            "type": "tool_result",
            "tool_use_id": tool_call.id,
            "content": content,
            "is_error": is_error,
        }

    def _finalize(self, verdict: Verdict) -> Verdict:
        verdict = check_evidence(verdict, self._repo)
        if verdict.verdict != "uncertain" and verdict.confidence < self._config.min_confidence:
            return downgrade(
                verdict, f"độ tin cậy {verdict.confidence} dưới {self._config.min_confidence}"
            )
        return verdict

    def _give_up(self, state: InvestigationState, status: Status, reason: str) -> Verdict:
        state.status = status
        return Verdict(verdict="uncertain", confidence=0, reasoning="", uncertain_reason=reason)


def downgrade(verdict: Verdict, reason: str) -> Verdict:
    return Verdict(
        verdict="uncertain",
        confidence=verdict.confidence,
        reasoning=verdict.reasoning,
        evidence=verdict.evidence,
        uncertain_reason=reason,
    )
