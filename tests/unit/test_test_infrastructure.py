import unittest

import pytest
from mapper.interfaces import LLMClientProtocol, LLMRequest, LLMResponse

from tests.fixtures.fake_llm import FakeLLMClient


class TestFakeLLMClient(unittest.TestCase):
    def test_protocol_structural_check(self):
        assert isinstance(FakeLLMClient(), LLMClientProtocol)

    def test_generate_deterministic_response(self):
        client = FakeLLMClient(responses={"report": "report-text"})
        request = LLMRequest(system_prompt="sys", user_prompt="some report", max_tokens=10, temperature=0.1)
        response = client.generate(request)
        self.assertEqual(response.text, "report-text")
        self.assertEqual(response.duration_seconds, 0.0)

    def test_generate_default_response(self):
        client = FakeLLMClient()
        request = LLMRequest(system_prompt="sys", user_prompt="unmatched", max_tokens=10, temperature=0.1)
        response = client.generate(request)
        self.assertEqual(response.text, "fake description")

    def test_request_log_records_requests(self):
        client = FakeLLMClient()
        request = LLMRequest(system_prompt="sys", user_prompt="u", max_tokens=10, temperature=0.1)
        client.generate(request)
        self.assertEqual(client.request_log, [request])

    def test_request_log_empty_when_no_requests(self):
        client = FakeLLMClient()
        self.assertEqual(client.request_log, [])

    def test_no_history_tools_reporting_in_requests(self):
        client = FakeLLMClient()
        request = LLMRequest(system_prompt="sys", user_prompt="task", max_tokens=10, temperature=0.1)
        client.generate(request)
        for logged in client.request_log:
            self.assertNotIn("history", logged.__dataclass_fields__)
            self.assertNotIn("tools", logged.__dataclass_fields__)
            self.assertNotIn("report", logged.__dataclass_fields__)


def test_tmp_project_structure(tmp_project):
    assert tmp_project.is_dir()
    assert (tmp_project / "src").is_dir()
    assert (tmp_project / "tests").is_dir()
    assert (tmp_project / "README.md").is_file()
    assert (tmp_project / "src" / "main.py").is_file()
    assert (tmp_project / "tests" / "test_main.py").is_file()


def test_fake_llm_fixture_available(fake_llm):
    assert isinstance(fake_llm, FakeLLMClient)


def test_tmp_project_fixture_available(tmp_project):
    assert tmp_project.is_dir()


if __name__ == "__main__":
    unittest.main()
