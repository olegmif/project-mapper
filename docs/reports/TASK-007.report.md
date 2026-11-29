# Отчёт по TASK-007 — создание иерархии исключений

## Статус
Выполнено.

## Выполненные работы

- Создан модуль `mapper/errors.py`:
  - `ProjectMapperError(Exception)` — базовый класс; `__init__(self, message: str = "")` сохраняет `message` и передаёт его в `Exception`.
  - прикладные исключения (наследуют `ProjectMapperError`):
    - `ConfigurationError`
    - `ScanError`
    - `ExclusionError`
    - `StateError`
    - `ContextBudgetError`
    - `AnalysisError`
    - `InterruptedError`
  - сете/HTTP/response-ошибки (наследуют `LLMClientError` → `ProjectMapperError`):
    - `LLMClientError`
    - `LLMConnectionError`
    - `LLMHTTPError`
    - `LLMResponseError`
- Создан файл тестов `tests/unit/test_errors.py` (unittest):
  - наследование: `ProjectMapperError` наследует `Exception`; все прикладные классы наследуют `ProjectMapperError`.
  - `isinstance(exc, ProjectMapperError)` для каждого прикладного исключения.
  - `LLMConnectionError`, `LLMHTTPError`, `LLMResponseError` — подклассы `LLMClientError`.
  - сообщение исключения сохраняется (`exc.message` и `str(exc)`).

Не использованы `SystemExit`/`KeyboardInterrupt` как прикладные исключения. Сторонние библиотеки не импортированы.

## Проверка

- `python -m pytest tests/unit/test_errors.py -q` — 4 passed.
- Импорт модуля `mapper.errors` — ок.

## Примечания

- Только разрешённые файлы `mapper/errors.py` и `tests/unit/test_errors.py` изменены; остальные файлы не модифицированы.
