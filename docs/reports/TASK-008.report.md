# Отчёт по TASK-008 — определение интерфейса LLM-клиента

## Статус
Выполнено.

## Выполненные работы

- Создан `mapper/interfaces.py`:
  - `LLMRequest` (`@dataclass(frozen=True)`) — системный и пользовательский промпты, `max_tokens`, `temperature`, опциональный `extra_body: dict | None`; поля не содержат history/tools/messages.
  - `LLMResponse` (`@dataclass(frozen=True)`) — финальный текст, `finish_reason`, токен-поля (`prompt_tokens`, `completion_tokens`, `reasoning_tokens`, `cached_tokens`), `time_to_first_token`, `duration_seconds`.
  - `LLMClientProtocol` (`typing.Protocol`, с `@runtime_checkable`) — методы `check_server()`, `list_models()`, `generate(request)`, `close()`.
- Создан `tests/unit/test_interfaces_llm.py`:
  - проверка, что `LLMClientProtocol` является `Protocol`;
  - структурная/isinstance-проверка поддельного класса с нужными методами;
  - отсутствие полей `messages`, `tools`, `history` в `LLMRequest`;
  - хранение `None` в токен-полях `LLMResponse`;
  - неизменяемость frozen-датаклассов (`FrozenInstanceError`).

Не импортируются httpx и сторонние библиотеки; используются type hints.

## Проверка

- `python -m pytest tests/unit/test_interfaces_llm.py -q` — 5 passed.

## Примечания

- Задача была выполнена для `TASK-008.md`; файлы, разрешённые в ТЗ, не изменялись сверх требуемых.
