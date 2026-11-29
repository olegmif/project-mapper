"""Типизированные исключения проекта."""


class ProjectMapperError(Exception):
    """Базовое исключение проекта."""

    def __init__(self, message: str = "") -> None:
        super().__init__(message)
        self.message = message


class ConfigurationError(ProjectMapperError):
    """Ошибка конфигурации."""


class ScanError(ProjectMapperError):
    """Ошибка сканирования."""


class ExclusionError(ProjectMapperError):
    """Ошибка исключений (exclusions)."""


class StateError(ProjectMapperError):
    """Ошибка состояния."""


class LLMClientError(ProjectMapperError):
    """Базовое исключение LLM-клиента."""


class LLMConnectionError(LLMClientError):
    """Ошибка связи с LLM."""


class LLMHTTPError(LLMClientError):
    """Ошибка HTTP-запроса к LLM."""


class LLMResponseError(LLMClientError):
    """Ошибка ответа от LLM."""


class ContextBudgetError(ProjectMapperError):
    """Превышение бюджета контекста."""


class AnalysisError(ProjectMapperError):
    """Ошибка анализа."""


class InterruptedError(ProjectMapperError):
    """Прерывание выполнения."""
