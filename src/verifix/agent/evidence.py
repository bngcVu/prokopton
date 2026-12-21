"""Kiểm tra mọi dòng bằng chứng có thật trong repo trước khi tin kết luận (SC-002)."""

from pathlib import Path

from verifix.domain.models import Evidence, Verdict
from verifix.preprocess.mask_secrets import mask_secrets
from verifix.tools.files import read_masked_lines


def _matches(evidence: Evidence, repo: Path) -> bool:
    try:
        lines = read_masked_lines(repo, evidence.path)
    except (OSError, ValueError):
        return False
    quoted = mask_secrets(evidence.content).strip()
    return (
        bool(quoted) and evidence.line <= len(lines) and lines[evidence.line - 1].strip() == quoted
    )


def check_evidence(verdict: Verdict, repo: Path) -> Verdict:
    """Bỏ trích dẫn sai; có trích dẫn sai thì hạ verdict xuống `uncertain`."""
    valid = [item for item in verdict.evidence if _matches(item, repo)]
    if len(valid) == len(verdict.evidence):
        return verdict
    wrong = len(verdict.evidence) - len(valid)
    return Verdict(
        verdict="uncertain",
        confidence=verdict.confidence,
        reasoning=verdict.reasoning,
        evidence=valid,
        uncertain_reason=f"{wrong} dòng bằng chứng không khớp với code",
    )
