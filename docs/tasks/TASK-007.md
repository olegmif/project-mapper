# TASK-007. Создать иерархию исключений
## Статус
pending

## Зависимости
TASK-002

## Цель
Определить типизированные исключения компонентов, чтобы вызывающий код мог различать классы ошибок (конфигурация, сканирование, HTTP, контекст, хранилище, прерывание).

## Разрешённые файлы
- `docs/tasks/TASK-002.md`
- `project_mapper/errors.py`
- `tests/unit/test_errors.py`

## Публичный интерфейс
```python
class ProjectMapperError(Exception): ...
class ConfigurationError(ProjectMapperError): ...
class ScanError(ProjectMapperError): ...
class ExclusionError(ProjectMapperError): ...
class StateError(ProjectMapperError): ...
class LLMClientError(ProjectMapperError): ...
class LLMConnectionError(LLMClientError): ...
class LLMHTTPError(LLMClientError): ...
class LLMResponseError(LLMClientError): ...
class ContextBudgetError(ProjectMapperError): ...
class AnalysisError(ProjectMapperError): ...
class InterruptedError(ProjectMapperError): ...
```


## Требования
- Базовый класс `ProjectMapperError` наследует `Exception`.
- Все прикладные исключения наследуют `ProjectMapperError`.
- Сетевые/HTTP/response-ошибки наследуют `LLMClientError`.
- Не использовать `SystemExit/KeyboardInterrupt` как прикладные исключения.
- Использовать type hints (сигнатуры `__init__` при необходимости).
- Не импортировать сторонние библиотеки.

## Тесты
- Иерархия наследования соответствует контракту.
- `isinstance(exc, ProjectMapperError)` для каждого прикладного исключения.
- `LLMConnectionError`, `LLMHTTPError`, `LLMResponseError` — подклассы `LLMClientError`.
- Сообщение исключения сохраняется.

## Критерии приёмки
- Модуль импортируется.
- Иерархия соответствует ТЗ (раздел 28).
- Тесты проходят.

## Команда проверки
```bash
python -m pytest tests/unit/test_errors.py -q
```
