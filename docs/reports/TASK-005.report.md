# Отчёт по TASK-005 — определение статусов обработки

## Статус
Выполнено.

## Выполненные работы

- Добавлен к перечислениям в пакете `mapper`:
  - `mapper/models.py` — `TaskStatus(str, Enum)` со строгими значениями:
    `PENDING = "pending"`, `PROCESSING = "processing"`, `COMPLETED = "completed"`,
    `FAILED = "failed"`, `SKIPPED = "skipped"`;
    атрибуты аннотированы с type hints (`PENDING: str = "pending"` и т.д.).
- Создан файл тестов:
  - `tests/unit/test_models_statuses.py` — проверяет:
    - присутствие все пяти статусов (`PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`, `SKIPPED`);
    - строковые значения совпадают с ТЗ;
    - `TaskStatus.PENDING == "pending"` истинно;
    - JSON-сериализация даёт строку (`json.dumps(...)` → `"pending"` и т.д.).

Статусы лишних не добавлялись; тип и значения соответствуют публичному интерфейсу в ТЗ.

## Проверка

- `python -m pytest tests/unit/test_models_statuses.py -q` — `4 passed`.
- `python -c "from mapper.models import TaskStatus; print(list(TaskStatus))"` — выведены все пять статусов со значениями `pending`, `processing`, `completed`, `failed`, `skipped`.
- `TaskStatus.PENDING == "pending"` — истинно.
- `json.dumps(TaskStatus.PENDING)` — `"pending"`.

## Примечания

- Задача была выполнена для `TASK-005.md`; изменены лишь разрешённые файлы (`mapper/models.py`, `tests/unit/test_models_statuses.py`).
