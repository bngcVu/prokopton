"""`verifix verify <semgrep.json> --repo <dir>` (contracts/cli.md)."""

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from verifix.agent.runner import AgentRunner
from verifix.agent.trace import new_trace, write_trace
from verifix.config import Config, load_config
from verifix.domain.models import Finding, Verdict
from verifix.llm.anthropic import AnthropicProvider
from verifix.llm.base import LLMAuthError, LLMProvider
from verifix.report.builder import ReportBuilder
from verifix.report.renderers import render_json, render_markdown
from verifix.sources.base import InputError
from verifix.sources.semgrep import SemgrepAdapter
from verifix.sources.semgrep_runner import SemgrepCLI
from verifix.tools.find_callers import FindCallersTool
from verifix.tools.read_file import ReadFileTool
from verifix.tools.registry import ToolRegistry
from verifix.tools.search_code import SearchCodeTool


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="verifix")
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify", help="xác minh một finding injection")
    verify.add_argument("findings", type=Path, help="output của semgrep --json")
    verify.add_argument("--repo", type=Path, required=True)
    verify.add_argument("--index", type=int, default=0)
    verify.add_argument("--out", type=Path, default=Path("verifix-out"))
    scan = commands.add_parser("scan", help="quét cả repo và xác minh mọi finding A05")
    scan.add_argument("repo", type=Path)
    scan.add_argument("--findings", type=Path, help="dùng output semgrep --json có sẵn")
    scan.add_argument("--config", default="p/owasp-top-ten", help="rule Semgrep khi tự quét")
    scan.add_argument("--out", type=Path, default=Path("verifix-out"))
    return parser


def _fail(code: int, message: str) -> int:
    print(f"verifix: {message}", file=sys.stderr)
    return code


def _registry(repo: Path) -> ToolRegistry:
    return ToolRegistry([ReadFileTool(repo), SearchCodeTool(repo), FindCallersTool(repo)])


def _run_one(
    llm: LLMProvider, repo: Path, config: Config, finding: Finding, trace_path: Path
) -> Verdict:
    runner = AgentRunner(llm, _registry(repo), repo, config)
    trace = new_trace(finding, config.model)
    try:
        return runner.investigate(finding, trace)
    finally:
        write_trace(trace, trace_path)


def _scan(args: argparse.Namespace, config: Config, llm: LLMProvider, semgrep: SemgrepCLI) -> int:
    if not args.repo.is_dir():
        return _fail(2, f"không có thư mục repo: {args.repo}")
    args.out.mkdir(parents=True, exist_ok=True)
    findings_path = args.findings
    if findings_path is None:
        try:
            output = semgrep.scan(args.repo)
        except InputError as error:
            return _fail(2, str(error))
        findings_path = args.out / "semgrep.json"
        findings_path.write_text(output, encoding="utf-8")
    try:
        findings = SemgrepAdapter(args.repo).load_all(findings_path)
    except InputError as error:
        return _fail(2, str(error))

    builder = ReportBuilder()
    print(f"verifix: {len(findings)} finding A05 để xác minh")
    for position, finding in enumerate(findings, 1):
        trace_name = f"{position:03d}-{Path(finding.path).stem}-{finding.line}.json"
        try:
            verdict = _run_one(llm, args.repo, config, finding, args.out / "traces" / trace_name)
        except LLMAuthError as error:
            return _fail(3, f"không gọi được model (chạy `ant auth login`?): {error}")
        builder.add(finding, verdict)
        print(f"  [{position}/{len(findings)}] {finding.path}:{finding.line} -> {verdict.verdict}")

    (args.out / "report.json").write_text(render_json(builder), encoding="utf-8")
    (args.out / "report.md").write_text(render_markdown(builder), encoding="utf-8")
    print(f"verifix: đã ghi {args.out / 'report.json'} và {args.out / 'report.md'}")
    return 0


def main(
    argv: list[str] | None = None,
    llm: LLMProvider | None = None,
    semgrep: SemgrepCLI | None = None,
) -> int:
    for stream in (sys.stdout, sys.stderr):
        # Console Windows mặc định không in được tiếng Việt.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = _parser().parse_args(argv)
    try:
        config = load_config()
    except ValidationError as error:
        return _fail(3, f"cấu hình sai: {error}")

    try:
        provider = llm or AnthropicProvider(config.model)
        if args.command == "scan":
            return _scan(args, config, provider, semgrep or SemgrepCLI(args.config))

        if not args.repo.is_dir():
            return _fail(2, f"không có thư mục repo: {args.repo}")
        try:
            finding = SemgrepAdapter(args.repo).load(args.findings, args.index)
        except InputError as error:
            return _fail(2, str(error))
        verdict = _run_one(provider, args.repo, config, finding, args.out / "trace.json")
    except LLMAuthError as error:
        return _fail(3, f"không gọi được model (chạy `ant auth login`?): {error}")

    output = verdict.model_dump_json(indent=2)
    (args.out / "verdict.json").write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
