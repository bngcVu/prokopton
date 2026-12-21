"""Xuất ReportBuilder ra JSON và Markdown."""

import json

from verifix.report.builder import ReportBuilder


def render_json(builder: ReportBuilder) -> str:
    data = {
        "summary": builder.summary(),
        "findings": [
            {"finding": entry.finding.model_dump(), "verdict": entry.verdict.model_dump()}
            for entry in builder.entries()
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def _first_line(text: str, limit: int = 140) -> str:
    return text.splitlines()[0][:limit] if text else ""


def render_markdown(builder: ReportBuilder) -> str:
    summary = builder.summary()
    total = sum(summary.values())
    lines = [
        "# Báo cáo Verifix",
        "",
        f"{total} finding — true_positive {summary['true_positive']}, "
        f"false_positive {summary['false_positive']}, uncertain {summary['uncertain']}.",
        "",
    ]
    if total:
        lines += [
            "| Verdict | Độ tin cậy | File:dòng | Rule | Tóm tắt | Cách sửa |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for entry in builder.entries():
            finding, verdict = entry.finding, entry.verdict
            summary_text = _first_line(verdict.uncertain_reason or verdict.reasoning)
            fix = _first_line(verdict.fix or "")
            lines.append(
                f"| {verdict.verdict} | {verdict.confidence:.2f} "
                f"| `{finding.path}:{finding.line}` | {finding.rule_id} "
                f"| {summary_text} | {fix} |"
            )
    return "\n".join(lines) + "\n"
