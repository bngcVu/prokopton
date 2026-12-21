"""Precision, recall, F1. "Dương tính" là lỗi thật."""

from typing import Any


def _ratio(top: float, bottom: float) -> float | None:
    return top / bottom if bottom else None


def score(labels: list[str], verdicts: list[str]) -> dict[str, Any]:
    """`uncertain` được tính là giữ lại finding (README: khi không chắc thì giữ)."""
    pairs = [
        (label == "true_positive", verdict != "false_positive")
        for label, verdict in zip(labels, verdicts, strict=True)
    ]
    tp = pairs.count((True, True))
    fp = pairs.count((False, True))
    fn = pairs.count((True, False))
    tn = pairs.count((False, False))
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": _ratio(tp, tp + fp),
        "recall": _ratio(tp, tp + fn),
        "f1": _ratio(2 * tp, 2 * tp + fp + fn) if tp else None,
        "fp_removed": _ratio(tn, tn + fp),
        "uncertain": verdicts.count("uncertain"),
    }
