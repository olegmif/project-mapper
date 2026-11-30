# TASK-019 Защитить обязательные поля HTTP-запроса

## Статус
pending

## Зависимости
TASK-018

## Цель
Реализовать проверку, что итоговое тело HTTP-запроса содержит обязательные поля и не содержит запрещённых, независимо от `extra_body`.

## Разрешённые файлы
- `mapper/config.py`
- `tests/unit/test_config_request_guard.py`
- `docs/tasks/TASK-018.md`

## Публичный интерфейс
```python
def validate_request_body(body: dict[str, object]) -> None:
    ...
```

## Требования
- Проверять наличие `model`, `messages`.
- Проверять, что `messages` — список непустых словарей с ролями `system` и `user` (минимум одно сообщение каждой роли).
- Проверять отсутствие `tools`, `tool_choice`, `functions`, `function_call`.
- Проверять, что `stream` — булево, если задан.
- При нарушении выбрасывать `ConfigError` с указанием поля.
- Не изменять `body`.
- Использовать type hints.

## Тесты
- Корректное тело проходит.
- Отсутствие `model` → `ConfigError`.
- Отсутствие `messages` → `ConfigError`.
- Пустой `messages` → `ConfigError`.
- Наличие `tools` → `ConfigError`.
- Наличие `tool_choice` → `ConfigError`.
- Наличие `functions` → `ConfigError`.
- Наличие `function_call` → `ConfigError`.
- Некорректный `stream` → `ConfigError`.
- Тело не мутируется.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Запрещённые поля блокируются.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_request_guard.py -q
```
