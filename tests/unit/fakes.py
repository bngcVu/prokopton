import copy
from typing import Any

from verifix.llm.base import LLMResponse


class FakeLLMProvider:
    """Trả lần lượt các response định sẵn và ghi lại messages đã nhận."""

    def __init__(self, responses: list[LLMResponse]) -> None:
        self._responses = list(responses)
        self.requests: list[list[dict[str, Any]]] = []

    def complete(
        self, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> LLMResponse:
        self.requests.append(copy.deepcopy(messages))
        if not self._responses:
            raise AssertionError("FakeLLMProvider hết response")
        return self._responses.pop(0)
