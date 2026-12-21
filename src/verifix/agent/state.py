from dataclasses import dataclass
from typing import Literal

Status = Literal["running", "concluded", "step_limit", "token_limit", "error"]


@dataclass
class InvestigationState:
    max_steps: int
    token_budget: int
    step: int = 0
    tokens: int = 0
    invalid_submissions: int = 0
    status: Status = "running"

    @property
    def next_step_is_last(self) -> bool:
        return self.step + 1 >= self.max_steps

    @property
    def over_budget(self) -> bool:
        return self.tokens >= self.token_budget
