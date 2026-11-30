# TASK-018 Реализовать поддержку extra_body

## Статус
pending

## Зависимости
TASK-011
TASK-016

## Цель
Реализовать объединение `extra_body` из профиля и этапа, а также защиту обязательных полей запроса от переопределения.

## Разрешённые файлы
- `mapper/config.py`
- `tests/unit/test_config_extra_body.py`
- `docs/tasks/TASK-011.md`
- `docs/tasks/TASK-016.md`


## Публичный интерфейс
```python
FORBIDDEN_EXTRA_BODY_KEYS: frozenset[str]

def merge_extra_body(
    profile_extra: dict[str, object],
    stage_extra: dict[str, object],
) -> dict[str, object]:
    ...
```

## Требования
- `FORBIDDEN_EXTRA_BODY_KEYS` должен содержать как минимум: `messages`, `tools`, `tool_choice`, `functions`, `function_call`.
- При обнаружении запрещённого ключа на любом уровне вложенности выбрасывать `ConfigError`.
- Объединять по ключам: значения этапа переопределяют значения профиля.
- Вложенные словари объединять рекурсивно.
- Не мутировать входные словари.
- Возвращать новый словарь.
- Использовать type hints.

## Тесты
- Объединение плоских словарей.
- Объединение вложенных словарей.
- Этап переопределяет профиль.
- Запрещённый ключ messages → `ConfigError`.
- Запрещённый ключ tools → `ConfigError`.
- Запрещённый ключ во вложенном словаре → `ConfigError`.
- Входные словари не мутируются.
- Пустые словари → пустой результат.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Запрещённые ключи блокируются.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_extra_body.py -q
```
