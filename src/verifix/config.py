"""Cấu hình từ biến môi trường, theo contracts/cli.md."""

import os
from collections.abc import Mapping

from pydantic import BaseModel, Field

_ENV = {
    "model": "VERIFIX_MODEL",
    "max_steps": "VERIFIX_MAX_STEPS",
    "token_budget": "VERIFIX_TOKEN_BUDGET",
    "min_confidence": "VERIFIX_MIN_CONFIDENCE",
}


class Config(BaseModel):
    model: str = "claude-opus-5-5"
    max_steps: int = Field(default=8, ge=1, le=8)
    token_budget: int = Field(default=60_000, ge=1)
    min_confidence: float = Field(default=0.6, ge=0, le=1)


def load_config(env: Mapping[str, str] | None = None) -> Config:
    source = os.environ if env is None else env
    values = {field: source[name] for field, name in _ENV.items() if source.get(name)}
    return Config.model_validate(values)
