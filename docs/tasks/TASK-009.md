# TASK-009. Определить интерфейс хранилища
## Статус
done

## Зависимости
- TASK-006
- TASK-007

## Цель
Определить контракт доступа к состоянию (SQLite), чтобы анализатор, планировщик и отчёт не зависели от конкретной реализации хранилища.

## Разрешённые файлы
`docs/tasks/TASK-006.md`
`docs/tasks/TASK-007.md`
`mapper/interfaces.py`
`tests/unit/test_interfaces_state.py`

## Публичный интерфейс
```python
from typing import Protocol
from mapper.models import (
    ResearchObject, AnalysisTask, AnalysisResult, RunStatistics,
    ObjectType, TaskStatus,
)

class StateStoreProtocol(Protocol):
    def initialize(self) -> None: ...
    def close(self) -> None: ...
    def upsert_object(self, obj: ResearchObject) -> None: ...
    def get_object(self, relative_path: str) -> ResearchObject | None: ...
    def list_children(self, parent_path: str | None, object_type: ObjectType | None = None) -> list[ResearchObject]: ...
    def enqueue_task(self, task: AnalysisTask) -> None: ...
    def update_task_status(self, object_path: str, status: TaskStatus, error: str | None = None) -> None: ...
    def get_task(self, object_path: str) -> AnalysisTask | None: ...
    def save_result(self, result: AnalysisResult) -> None: ...
    def get_result(self, object_path: str) -> AnalysisResult | None: ...
    def reset_processing_tasks(self) -> int: ...
    def delete_object(self, relative_path: str) -> None: ...
    def get_statistics(self) -> RunStatistics: ...
```

## Требования
- Использовать typing.Protocol.
- Контракт покрывает: инициализацию, закрытие, upsert объектов, чтение объектов и детей, очередь задач, смену статусов, сохранение и чтение результатов, сброс processing → pending, удаление объектов, статистику.
- Контракт не содержит методов, зависящих от конкретной схемы SQLite.
- Не импортировать sqlite3 и сторонние библиотеки.
- Использовать type hints.

## Тесты
- `StateStoreProtocol` — Protocol.
- Поддельная in-memory реализация удовлетворяет контракту (структурно).
- Метод `reset_processing_tasks` присутствует.
- Сигнатуры соответствуют контракту.

## Критерии приёмки
- Контракт импортируется.
- Методы соответствуют требованиям ТЗ (раздел 18).
- Тесты проходят.

## Команда проверки
```bash
python -m pytest tests/unit/test_interfaces_state.py -q
```
