# TASK-005. Определить статусы обработки
## Статус
pending

## Зависимости
TASK-002

## Цель
Определить перечисление статусов обработки задач, используемое в хранилище и планировщике.

## Разрешённые файлы
- `docs/tasks/TASK-002`
- `project_mapper/models.py`
- `tests/unit/test_models_statuses.py`

## Публичный интерфейс
```python
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
```

## Требования
- Реализовать `TaskStatus` как str-совместимый Enum.
- Значения строго: `pending`, `processing`, `completed`, `failed`, `skipped`.
- Не добавлять иные статусы.
- Использовать type hints.

## Тесты
Все пять статусов присутствуют.
Строковые значения совпадают с ТЗ.
`TaskStatus.PENDING == "pending"` истинно.
Сериализация в JSON даёт строку.

# Критерии приёмки
- `TaskStatus` определён и импортируется.
- Набор значений точно соответствует ТЗ.
- Тесты проходят.

# Команда проверки
```bash
python -m pytest tests/unit/test_models_statuses.py -q
```
