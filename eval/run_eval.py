"""Chấm 3 cấu hình trên bộ nhãn.

A: Semgrep thuần, coi mọi finding là lỗi thật.
B: LLM gọi một lần, không có tool.
C: agent có tool.

Chạy: uv run --env-file .env python -m eval.run_eval
Kết quả được lưu sau mỗi finding; chạy lại thì bỏ qua finding đã xong và thử lại finding lỗi.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from eval.metrics import score
from verifix.agent.runner import AgentRunner
from verifix.agent.trace import new_trace, write_trace
from verifix.config import Config, load_config
from verifix.domain.models import Finding
from verifix.llm.anthropic import AnthropicProvider
from verifix.llm.base import LLMAuthError, LLMProvider
from verifix.tools.files import read_masked_lines
from verifix.tools.find_callers import FindCallersTool
from verifix.tools.read_file import ReadFileTool
from verifix.tools.registry import ToolRegistry
from verifix.tools.search_code import SearchCodeTool

LABELS = ("true_positive", "false_positive")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="eval.run_eval")
    parser.add_argument("--labels", type=Path, default=Path("eval/labels/juice_shop.json"))
    parser.add_argument("--repo", type=Path, default=Path("../juice-shop-eval"))
    parser.add_argument("--configs", nargs="+", choices=["A", "B", "C"], default=["A", "B", "C"])
    parser.add_argument("--only", nargs="+", type=int, help="chỉ chạy các index này")
    parser.add_argument("--out", type=Path, help="mặc định eval/results/<model>.json")
    parser.add_argument("--traces", type=Path, default=Path("verifix-out/eval"))
    return parser


def _load(labels: Path, repo: Path, only: list[int] | None) -> list[tuple[dict[str, Any], Finding]]:
    rows = json.loads(labels.read_text(encoding="utf-8-sig"))["findings"]
    if only:
        rows = [row for row in rows if row["index"] in only]
    if not rows:
        raise ValueError("không có finding nào để chạy")
    missing = [row["index"] for row in rows if row["label"] not in LABELS]
    if missing:
        raise ValueError(f"finding chưa gán nhãn hợp lệ: {missing}")

    scans: dict[str, list[dict[str, Any]]] = {}
    loaded = []
    for row in rows:
        if row["scan"] not in scans:
            text = Path(row["scan"]).read_text(encoding="utf-8-sig")
            scans[row["scan"]] = json.loads(text)["results"]
        if not 1 <= row["line"] <= len(read_masked_lines(repo, row["path"])):
            raise ValueError(f"{row['path']} không có dòng {row['line']}")
        finding = Finding(
            rule_id=row["check_id"],
            category=row["category"],
            message=scans[row["scan"]][row["index"]]["extra"].get("message", ""),
            path=row["path"],
            line=row["line"],
        )
        loaded.append((row, finding))
    return loaded


def _investigate(
    name: str, finding: Finding, llm: LLMProvider, repo: Path, config: Config, trace_path: Path
) -> dict[str, Any]:
    if name == "B":
        registry = ToolRegistry([])
        config = config.model_copy(update={"max_steps": 1})
    else:
        registry = ToolRegistry([ReadFileTool(repo), SearchCodeTool(repo), FindCallersTool(repo)])
    trace = new_trace(finding, config.model)
    try:
        verdict = AgentRunner(llm, registry, repo, config).investigate(finding, trace)
    finally:
        write_trace(trace, trace_path)
    return {
        "verdict": verdict.verdict,
        "confidence": verdict.confidence,
        "reasoning": verdict.reasoning,
        "uncertain_reason": verdict.uncertain_reason,
        "stop_reason": trace.stop_reason,
        "tokens": trace.total_tokens,
        "steps": max((step.index for step in trace.steps), default=0),
        "seconds": round(trace.duration_seconds, 2),
    }


def _summary(runs: list[dict[str, Any]]) -> dict[str, Any]:
    result = score([run["label"] for run in runs], [run["verdict"] for run in runs])
    result["findings"] = len(runs)
    result["errors"] = sum(run.get("stop_reason") == "error" for run in runs)
    for key in ("tokens", "steps", "seconds"):
        result[f"avg_{key}"] = round(sum(run.get(key, 0) for run in runs) / len(runs), 2)
    return result


def _show(summary: dict[str, dict[str, Any]]) -> None:
    def percent(value: float | None) -> str:
        return "-" if value is None else f"{value:.0%}"

    print("\n| Cấu hình | Precision | Recall | F1 | Báo sai loại được | uncertain | lỗi |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for name, row in sorted(summary.items()):
        print(
            f"| {name} | {percent(row['precision'])} ({row['tp']}/{row['tp'] + row['fp']}) "
            f"| {percent(row['recall'])} ({row['tp']}/{row['tp'] + row['fn']}) "
            f"| {percent(row['f1'])} | {percent(row['fp_removed'])} "
            f"| {row['uncertain']} | {row['errors']} |"
        )


def main(argv: list[str] | None = None, llm: LLMProvider | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = _parser().parse_args(argv)
    try:
        config = load_config()
        if not args.repo.is_dir():
            raise ValueError(f"không có {args.repo}, tạo bằng eval.strip_repo trước")
        findings = _load(args.labels, args.repo, args.only)
        out = args.out or Path("eval/results") / f"{config.model}.json"
        saved: dict[str, Any] = {"config": config.model_dump(), "runs": {}}
        if out.exists():
            saved = json.loads(out.read_text(encoding="utf-8"))
            if saved["config"] != config.model_dump():
                raise ValueError(f"{out} được chạy với cấu hình khác, dùng --out khác")
    except (OSError, ValueError, KeyError, IndexError) as error:
        print(f"run_eval: {error}", file=sys.stderr)
        return 2

    out.parent.mkdir(parents=True, exist_ok=True)
    summary: dict[str, dict[str, Any]] = {}
    for name in args.configs:
        done = {(run["scan"], run["index"]): run for run in saved["runs"].get(name, [])}
        for position, (row, finding) in enumerate(findings, 1):
            key = (row["scan"], row["index"])
            old = done.get(key)
            if name == "A":
                done[key] = {"verdict": "true_positive"}
            elif old is None or old.get("stop_reason") == "error":
                try:
                    llm = llm or AnthropicProvider(config.model)
                    trace_path = (
                        args.traces / name / f"{Path(row['scan']).stem}-{row['index']}.json"
                    )
                    done[key] = _investigate(name, finding, llm, args.repo, config, trace_path)
                except LLMAuthError as error:
                    print(f"run_eval: không gọi được model: {error}", file=sys.stderr)
                    return 3
                print(f"{name} {position}/{len(findings)} #{row['index']}: {done[key]['verdict']}")
            # Nhãn luôn lấy từ file nhãn hiện tại, kể cả với kết quả đã lưu
            done[key] |= {"scan": row["scan"], "index": row["index"], "label": row["label"]}
            saved["runs"][name] = list(done.values())
            summary[name] = _summary(
                [done[(r["scan"], r["index"])] for r, _ in findings[:position]]
            )
            saved["summary"] = {**saved.get("summary", {}), name: summary[name]}
            out.write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _show(summary)
    print(f"\nKết quả chi tiết: {out}")
    return 1 if any(row["errors"] for row in summary.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
