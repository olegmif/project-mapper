import unittest

from mapper.errors import (
    ProjectMapperError,
    ConfigurationError,
    ScanError,
    ExclusionError,
    StateError,
    LLMClientError,
    LLMConnectionError,
    LLMHTTPError,
    LLMResponseError,
    ContextBudgetError,
    AnalysisError,
    InterruptedError,
)


class TestErrorHierarchy(unittest.TestCase):
    def test_base_exception_inheritance(self):
        self.assertTrue(issubclass(ProjectMapperError, Exception))

    def test_all_errors_inherit_project_mapper_error(self):
        for cls in (
            ConfigurationError,
            ScanError,
            ExclusionError,
            StateError,
            LLMClientError,
            LLMConnectionError,
            LLMHTTPError,
            LLMResponseError,
            ContextBudgetError,
            AnalysisError,
            InterruptedError,
        ):
            self.assertTrue(issubclass(cls, ProjectMapperError))
            self.assertTrue(isinstance(cls("msg"), ProjectMapperError))

    def test_llm_errors_are_subclasses_of_llm_client_error(self):
        for cls in (LLMConnectionError, LLMHTTPError, LLMResponseError):
            self.assertTrue(issubclass(cls, LLMClientError))
            self.assertTrue(issubclass(cls, ProjectMapperError))

    def test_message_is_preserved(self):
        for cls in (
            ProjectMapperError,
            ConfigurationError,
            ScanError,
            ExclusionError,
            StateError,
            LLMClientError,
            LLMConnectionError,
            LLMHTTPError,
            LLMResponseError,
            ContextBudgetError,
            AnalysisError,
            InterruptedError,
        ):
            exc = cls("test message")
            self.assertEqual(exc.message, "test message")
            self.assertEqual(str(exc), "test message")


if __name__ == "__main__":
    unittest.main()
