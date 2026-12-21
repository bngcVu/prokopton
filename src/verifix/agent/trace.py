"""Ghi lại quá trình điều tra (data-model.md, mục Trace).

Mọi nội dung được che secret ngay khi đưa vào trace, nên trace trong bộ nhớ cũng không chứa secret.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from verifix.domain.models import Finding, Trace, TraceStep, Verdict
from verifix.preprocess.mask_secrets import mask_secrets


def _mask(value: Any) -> Any:
    if isinstance(value, str):
        return mask_secrets(value)
    if isinstance(value, list):
        return [_mask(item) for item in value]
    if isinstance(value, dict):
        return {_mask(key): _mask(item) for key, item in value.items()}
    return value


def new_trace(finding: Finding, model: str) -> Trace:
    return Trace(
        finding=Finding.model_validate(_mask(finding.model_dump())),
        model=model,
        started_at=datetime.now(timezone.utc),
    )


def add_step(trace: Trace, step: TraceStep) -> None:
    trace.steps.append(TraceStep.model_validate(_mask(step.model_dump())))


def finish(
    trace: Trace, verdict: Verdict | None, stop_reason: str, tokens: int, seconds: float
) -> None:
    if verdict is not None:
        trace.verdict = Verdict.model_validate(_mask(verdict.model_dump()))
    trace.stop_reason = stop_reason
    trace.total_tokens = tokens
    trace.duration_seconds = seconds


def write_trace(trace: Trace, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(trace.model_dump_json(indent=2) + "\n", encoding="utf-8")
