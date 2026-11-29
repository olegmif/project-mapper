import unittest
from dataclasses import FrozenInstanceError

from mapper.interfaces import (
    LLMRequest,
    LLMResponse,
    LLMClientProtocol,
)


class DummyLLMClient:
    def check_server(self) -> None:
        pass

    def list_models(self) -> list[str]:
        return ["model-a"]

    def generate(self, request: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="ok",
            finish_reason="stop",
            prompt_tokens=None,
            completion_tokens=None,
            reasoning_tokens=None,
            cached_tokens=None,
            time_to_first_token=None,
            duration_seconds=0.1,
        )

    def close(self) -> None:
        pass


class TestLLMClientProtocol(unittest.TestCase):
    def test_protocol_is_protocol(self):
        self.assertTrue(LLMClientProtocol._is_protocol)

    def test_dummy_class_passes_isinstance(self):
        self.assertIsInstance(DummyLLMClient(), LLMClientProtocol)

    def test_request_has_no_forbidden_fields(self):
        fields = {f.name for f in LLMRequest.__dataclass_fields__.values()}
        self.assertNotIn("messages", fields)
        self.assertNotIn("tools", fields)
        self.assertNotIn("history", fields)

    def test_response_stores_none_in_token_fields(self):
        response = LLMResponse(
            text="hello",
            finish_reason=None,
            prompt_tokens=None,
            completion_tokens=None,
            reasoning_tokens=None,
            cached_tokens=None,
            time_to_first_token=None,
            duration_seconds=1.0,
        )
        self.assertIsNone(response.prompt_tokens)
        self.assertIsNone(response.completion_tokens)
        self.assertIsNone(response.reasoning_tokens)
        self.assertIsNone(response.cached_tokens)

    def test_frozen_dataclasses_are_immutable(self):
        request = LLMRequest(
            system_prompt="sys",
            user_prompt="user",
            max_tokens=100,
            temperature=0.5,
        )
        response = LLMResponse(
            text="t",
            finish_reason=None,
            prompt_tokens=None,
            completion_tokens=None,
            reasoning_tokens=None,
            cached_tokens=None,
            time_to_first_token=None,
            duration_seconds=0.0,
        )
        with self.assertRaises(FrozenInstanceError):
            request.system_prompt = "changed"
        with self.assertRaises(FrozenInstanceError):
            response.text = "changed"


if __name__ == "__main__":
    unittest.main()
