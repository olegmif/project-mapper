# TASK-004. Определить типы объектов исследования
## Статус
pending

## Зависимости
TASK-002

## Цель
Определить перечисление типов объектов исследования, используемое во всех последующих модулях.

## Разрешённые файлы
`docs/tasks/TASK-002.md`
`project_mapper/models.py`
`tests/unit/test_models_object_types.py`

## Публичный интерфейс
```python
from enum import Enum

class ObjectType(str, Enum):
    FILE = "file"
    DIRECTORY = "directory"
    FILE_CHUNK = "file_chunk"
    SUMMARY_GROUP = "summary_group"
    PROJECT = "project"
```    

## Требования
- Реализовать `ObjectType` как str-совместимый `Enum`.
- Значения строго: `file`, `directory`, `file_chunk`, `summary_group`, `project`.
- Не добавлять иные типы.
- Использовать type hints.
- Не импортировать сторонние библиотеки.

## Тесты
- Все пять значений присутствуют.
- Значения совпадают со строковыми литералами.
- `ObjectType.FILE == "file"` истинно (str-совместимость).
- Перечисление сериализуется в JSON как строка.

## Критерии приёмки
- `ObjectType` определён и импортируется.
- Набор значений точно соответствует ТЗ.
- Тесты проходят.

## Команда проверки
```bash
python -m pytest tests/unit/test_models_object_types.py -q
```
