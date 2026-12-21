"""`verifix verify <semgrep.json> --repo <dir>` (contracts/cli.md)."""

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from verifix.agent.runner import AgentRunner
from verifix.agent.trace import new_trace, write_trace
from verifix.config import load_config
from verifix.llm.anthropic import AnthropicProvider
from verifix.llm.base import LLMAuthError, LLMProvider
from verifix.sources.base import InputError
from verifix.sources.semgrep import SemgrepAdapter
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
    return parser


def _fail(code: int, message: str) -> int:
    print(f"verifix: {message}", file=sys.stderr)
    return code


def main(argv: list[str] | None = None, llm: LLMProvider | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        # Console Windows mặc định không in được tiếng Việt.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = _parser().parse_args(argv)
    try:
        config = load_config()
    except ValidationError as error:
        return _fail(3, f"cấu hình sai: {error}")
    if not args.repo.is_dir():
        return _fail(2, f"không có thư mục repo: {args.repo}")
    try:
        finding = SemgrepAdapter(args.repo).load(args.findings, args.index)
    except InputError as error:
        return _fail(2, str(error))
    try:
        provider = llm or AnthropicProvider(config.model)
        registry = ToolRegistry(
            [ReadFileTool(args.repo), SearchCodeTool(args.repo), FindCallersTool(args.repo)]
        )
        runner = AgentRunner(provider, registry, args.repo, config)
        trace = new_trace(finding, config.model)
        try:
            verdict = runner.investigate(finding, trace)
        finally:
            write_trace(trace, args.out / "trace.json")
    except LLMAuthError as error:
        return _fail(3, f"không gọi được model (chạy `ant auth login`?): {error}")

    output = verdict.model_dump_json(indent=2)
    (args.out / "verdict.json").write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
