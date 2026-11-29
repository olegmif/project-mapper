# TASK-010. Настроить инфраструктуру тестирования
## Статус
pending

## Зависимости
TASK-003
TASK-008

## Цель
Создать общие фикстуры pytest: временные каталоги проекта и поддельный LLM-клиент с детерминированными ответами, чтобы последующие задачи тестировались без реальной модели.

## Разрешённые файлы
- `docs/tasks/TASK-003.md`
- `docs/tasks/TASK-008.md`
- `tests/conftest.py`
- `tests/fixtures/fake_llm.py`
- `tests/unit/test_test_infrastructure.py`

## Публичный интерфейс
```python
# tests/fixtures/fake_llm.py
from mapper.interfaces import LLMClientProtocol, LLMRequest, LLMResponse

class FakeLLMClient(LLMClientProtocol):
    def __init__(self, responses: dict[str, str] | None = None, default: str = "fake description") -> None: ...
    def check_server(self) -> None: ...
    def list_models(self) -> list[str]: ...
    def generate(self, request: LLMRequest) -> LLMResponse: ...
    def close(self) -> None: ...
    @property
    def request_log(self) -> list[LLMRequest]: ...
```

```python
# tests/conftest.py
import pytest
from pathlib import Path

@pytest.fixture
def tmp_project(tmp_path: Path) -> Path: ...
@pytest.fixture
def fake_llm() -> FakeLLMClient: ...
```

## Требования
- `FakeLLMClient` реализует `LLMClientProtocol`.
- Ответы детерминированы; поддерживается сопоставление по подстроке пути в промпте и значение по умолчанию.
- `request_log` позволяет проверять, какие запросы уходили (для инвариантов «нет истории», «нет отчёта», «нет tools»).
- `tmp_project` создаёт временный каталог проекта с несколькими файлами и подкаталогами для тестов.
- Не обращаться к сети и реальной модели.
- Использовать type hints.
- Не добавлять сторонние зависимости кроме `pytest`.

## Тесты
- `FakeLLMClient` проходит структурную проверку `LLMClientProtocol`.
- `generate` возвращает детерминированный `LLMResponse`.
- `request_log` фиксирует отправленные запросы.
- `tmp_project` создаёт ожидаемую структуру.
- Фикстуры доступны в тестах.

## Критерии приёмки
- Инфраструктура импортируется.
- Тесты без сети и модели проходят.
- `FakeLLMClient` позволяет проверить отсутствие истории/инструментов/отчётов в запросах.

## Команда проверки
```bash
python -m pytest tests/unit/test_test_infrastructure.py -q
```
