"""Model dữ liệu, theo specs/001-verify-a05-finding/data-model.md."""

from datetime import datetime
from pathlib import PurePosixPath, PureWindowsPath
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

Category = Literal["sql_injection", "nosql_injection", "xss", "command_injection", "code_injection"]
VerdictLabel = Literal["true_positive", "false_positive", "uncertain"]


class Finding(BaseModel):
    rule_id: str = Field(min_length=1)
    category: Category
    message: str
    path: str = Field(min_length=1)
    line: int = Field(ge=1)

    @field_validator("path")
    @classmethod
    def _relative(cls, value: str) -> str:
        if PurePosixPath(value).anchor or PureWindowsPath(value).anchor:
            raise ValueError("path phải là đường dẫn tương đối trong repo")
        return value


class Evidence(BaseModel):
    path: str = Field(min_length=1)
    line: int = Field(ge=1)
    content: str
    role: str


class Verdict(BaseModel):
    verdict: VerdictLabel
    confidence: float = Field(ge=0, le=1)
    reasoning: str
    evidence: list[Evidence] = Field(default_factory=list)
    fix: str | None = None
    uncertain_reason: str | None = None

    @model_validator(mode="after")
    def _required_by_label(self) -> "Verdict":
        if self.verdict != "uncertain" and not self.evidence:
            raise ValueError("cần ít nhất một evidence khi verdict khác uncertain")
        if self.verdict == "true_positive" and not self.fix:
            raise ValueError("cần fix khi verdict là true_positive")
        if self.verdict == "uncertain" and not self.uncertain_reason:
            raise ValueError("cần uncertain_reason khi verdict là uncertain")
        return self


class TraceStep(BaseModel):
    index: int = Field(ge=1)
    text: str = ""
    tool_name: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output: str | None = None
    is_error: bool = False
    input_tokens: int = 0
    output_tokens: int = 0
    duration_seconds: float = 0.0


class Trace(BaseModel):
    finding: Finding
    model: str
    started_at: datetime
    steps: list[TraceStep] = Field(default_factory=list)
    verdict: Verdict | None = None
    total_tokens: int = 0
    duration_seconds: float = 0.0
    stop_reason: str | None = None
