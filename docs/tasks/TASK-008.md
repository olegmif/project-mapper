# TASK-008. Определить интерфейс LLM-клиента
## Статус
pending

## Зависимости
- TASK-006
- TASK-007

## Цель
Определить независимый контракт LLM-клиента, чтобы анализатор не зависел от конкретной реализации HTTP и его можно было заменить тестовой реализацией.

## Разрешённые файлы
- `mapper/interfaces.py`
- `tests/unit/test_interfaces_llm.py`
- `docs/tasks/TASK-006.md`
- `docs/tasks/TASK-007.md`

## Публичный интерфейс
```python
from dataclasses import dataclass
from typing import Protocol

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

class LLMClientProtocol(Protocol):
    def check_server(self) -> None: ...
    def list_models(self) -> list[str]: ...
    def generate(self, request: LLMRequest) -> LLMResponse: ...
    def close(self) -> None: ...
```


## Требования
- Использовать typing.Protocol (без наследования от abc.ABC).
- `LLMRequest` содержит только системный и пользовательский промпты текущей задачи, параметры генерации и `extra_body`.
- `LLMRequest` не содержит истории сообщений, tools, ссылок на отчёт.
- `LLMResponse` содержит финальный текст, finish_reason, токены (включая reasoning и cached), метрики времени.
- `LLMClientProtocol` содержит методы проверки сервера, списка моделей, генерации и закрытия.
- Не импортировать httpx и сторонние библиотеки.
- Использовать type hints.

## Тесты
- `LLMClientProtocol` — Protocol.
- Поддельный класс с нужными методами проходит isinstance-проверку через runtime_checkable (если он объявлен) или структурную проверку.
- `LLMRequest` не содержит полей messages, tools, history.
- `LLMResponse` хранит None в токен-полях.
- frozen-датаклассы неизменяемы.

## Критерии приёмки
- Контракт импортируется.
- Запрос не содержит запрещённых полей.
- Тесты проходят.

## Команда проверки
```bash
python -m pytest tests/unit/test_interfaces_llm.py -q
````
