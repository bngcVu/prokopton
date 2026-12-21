"""Gom (Finding, Verdict) của một lượt `verifix scan` lại thành một báo cáo (pattern Builder)."""

from dataclasses import dataclass, field

from verifix.domain.models import Finding, Verdict, VerdictLabel


@dataclass
class ReportEntry:
    finding: Finding
    verdict: Verdict


@dataclass
class ReportBuilder:
    _entries: list[ReportEntry] = field(default_factory=list)

    def add(self, finding: Finding, verdict: Verdict) -> None:
        self._entries.append(ReportEntry(finding, verdict))

    def entries(self) -> list[ReportEntry]:
        return list(self._entries)

    def summary(self) -> dict[VerdictLabel, int]:
        counts: dict[VerdictLabel, int] = {
            "true_positive": 0,
            "false_positive": 0,
            "uncertain": 0,
        }
        for entry in self._entries:
            counts[entry.verdict.verdict] += 1
        return counts
