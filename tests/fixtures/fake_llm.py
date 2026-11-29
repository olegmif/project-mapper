from mapper.interfaces import LLMClientProtocol, LLMRequest, LLMResponse


class FakeLLMClient(LLMClientProtocol):
    def __init__(self, responses: dict[str, str] | None = None, default: str = "fake description") -> None:
        self._responses = responses or {}
        self._default = default
        self._request_log: list[LLMRequest] = []

    def check_server(self) -> None:
        return None

    def list_models(self) -> list[str]:
        return ["fake-model"]

    def generate(self, request: LLMRequest) -> LLMResponse:
        self._request_log.append(request)
        for key, text in self._responses.items():
            if key in request.user_prompt or key in request.system_prompt:
                return LLMResponse(
                    text=text,
                    finish_reason="stop",
                    prompt_tokens=None,
                    completion_tokens=None,
                    reasoning_tokens=None,
                    cached_tokens=None,
                    time_to_first_token=None,
                    duration_seconds=0.0,
                )
        return LLMResponse(
            text=self._default,
            finish_reason="stop",
            prompt_tokens=None,
            completion_tokens=None,
            reasoning_tokens=None,
            cached_tokens=None,
            time_to_first_token=None,
            duration_seconds=0.0,
        )

    def close(self) -> None:
        return None

    @property
    def request_log(self) -> list[LLMRequest]:
        return list(self._request_log)
