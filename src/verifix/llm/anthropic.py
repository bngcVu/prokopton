"""Gọi Claude qua SDK chính thức (research.md, mục "Lưu ý API")."""

from typing import Any

import anthropic

from verifix.llm.base import LLMAuthError, LLMError, LLMResponse, ToolCall

MAX_TOKENS = 16_000
# Model hỗ trợ `fallbacks="default"`; model khác nhận tham số này sẽ lỗi.
_FALLBACK_PREFIXES = ("claude-opus-5", "claude-sonnet-5-5", "claude-fable-5")
_NO_EFFORT_PREFIXES = ("claude-haiku-4", "claude-sonnet-4-5")


class AnthropicProvider:
    def __init__(self, model: str, client: anthropic.Anthropic | None = None) -> None:
        self._model = model
        try:
            self._client = client or anthropic.Anthropic()
        except anthropic.AnthropicError as error:
            raise LLMAuthError(str(error)) from error

    def complete(
        self, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> LLMResponse:
        request: dict[str, Any] = {
            "model": self._model,
            "max_tokens": MAX_TOKENS,
            "system": system,
            "messages": messages,
            "tools": tools,
            "cache_control": {"type": "ephemeral"},
        }
        if not self._model.startswith(_NO_EFFORT_PREFIXES):
            request["output_config"] = {"effort": "high"}
        if self._model.startswith(_FALLBACK_PREFIXES):
            request["betas"] = ["server-side-fallback-2026-07-01"]
            request["fallbacks"] = "default"
        try:
            message = self._client.beta.messages.create(**request)
        except (
            anthropic.AuthenticationError,
            anthropic.PermissionDeniedError,
            anthropic.NotFoundError,
        ) as error:
            raise LLMAuthError(str(error)) from error
        except anthropic.AnthropicError as error:
            raise LLMError(str(error)) from error
        except TypeError as error:
            # SDK ném TypeError khi không tìm thấy thông tin đăng nhập nào.
            if "authentication" not in str(error):
                raise
            raise LLMAuthError(str(error)) from error

        usage = message.usage
        return LLMResponse(
            content=[block.to_dict(mode="json") for block in message.content],
            text="".join(b.text for b in message.content if b.type == "text"),
            tool_calls=[
                ToolCall(id=b.id, name=b.name, input=dict(b.input))
                for b in message.content
                if b.type == "tool_use"
            ],
            stop_reason=message.stop_reason or "",
            input_tokens=usage.input_tokens
            + (usage.cache_creation_input_tokens or 0)
            + (usage.cache_read_input_tokens or 0),
            output_tokens=usage.output_tokens,
        )
