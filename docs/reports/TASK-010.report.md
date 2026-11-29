# Отчёт по TASK-010 — настройка инфраструктуры тестирования

## Статус
Выполнено.

## Выполненные работы

- Создан `tests/fixtures/fake_llm.py` — `FakeLLMClient`, реализующая `LLMClientProtocol`:
  - `__init__(responses: dict[str, str] | None = None, default: str = "fake description")`;
  - `check_server() -> None`, `list_models() -> list[str]`, `close() -> None`;
  - `generate(request: LLMRequest) -> LLMResponse` — детерминированный ответ по подстроке пути
    в промпте (system_prompt или user_prompt) либо заданный дефолт;
  - `request_log` (property) — список отправленных `LLMRequest` для проверки инвариантов
    «нет истории», «нет отчёта», «нет tools».
- Создан `tests/conftest.py` — фикстуры pytest:
  - `tmp_project(tmp_path: Path) -> Path` — временный каталог проекта с файлами (`README.md`,
    `src/main.py`, `tests/test_main.py`) и подкаталогами (`src`, `tests`);
  - `fake_llm() -> FakeLLMClient` — поддельный LLM-клиент без сети и реальной модели.
- Создан `tests/unit/test_test_infrastructure.py` — тесты:
  - `FakeLLMClient` проходит структурную проверку `LLMClientProtocol`;
  - `generate` возвращает детерминированный `LLMResponse` (по подстроке и по умолчанию);
  - `request_log` фиксирует отправленные запросы;
  - `tmp_project` создаёт ожидаемую структуру;
  - фикстуры доступны в тестах;
  - запросы не содержат истории/инструментов/отчёта (`__dataclass_fields__` проверены).

Type hints использованы; сторонних зависимостей кроме `pytest` не добавлено.

## Проверка

- `python -m pytest tests/unit/test_test_infrastructure.py -q` — 9 passed.

## Примечания

- Задача выполнена для `TASK-010.md`; разрешённые файлы не изменялись сверх требуемого.
