from pathlib import Path
from typing import Any

from verifix.llm.base import LLMResponse, ToolCall

SAMPLE_REPO = Path(__file__).parent.parent / "fixtures" / "sample_app"
FIXTURES = SAMPLE_REPO.parent
SQLI_LINE = """return db.query("SELECT * FROM users WHERE email = '" + email + "'");"""


def call(name: str, input: dict[str, Any], tokens: int = 100, id: str = "t1") -> LLMResponse:
    return LLMResponse(
        content=[{"type": "tool_use", "id": id, "name": name, "input": input}],
        tool_calls=[ToolCall(id=id, name=name, input=input)],
        stop_reason="tool_use",
        input_tokens=tokens,
    )


def verdict_input(**overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "verdict": "true_positive",
        "confidence": 0.9,
        "reasoning": "email đi thẳng vào câu truy vấn",
        "evidence": [
            {"path": "src/routes/login.ts", "line": 6, "content": SQLI_LINE, "role": "sink"}
        ],
        "fix": "dùng truy vấn tham số hóa",
        "uncertain_reason": None,
    }
    data.update(overrides)
    return data


def submit(**overrides: Any) -> LLMResponse:
    return call("submit_verdict", verdict_input(**overrides), id="v1")
