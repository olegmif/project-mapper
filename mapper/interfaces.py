from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class LLMRequest:
    system_prompt: str
    user_prompt: str
    max_tokens: int
    temperature: float
    extra_body: dict | None = None


@dataclass(frozen=True)
class LLMResponse:
    text: str
    finish_reason: str | None
    prompt_tokens: int | None
    completion_tokens: int | None
    reasoning_tokens: int | None
    cached_tokens: int | None
    time_to_first_token: float | None
    duration_seconds: float


@runtime_checkable
class LLMClientProtocol(Protocol):
    def check_server(self) -> None: ...
    def list_models(self) -> list[str]: ...
    def generate(self, request: LLMRequest) -> LLMResponse: ...
    def close(self) -> None: ...
