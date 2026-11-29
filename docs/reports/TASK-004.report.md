# Отчёт по TASK-004 — определение типов объектов исследования

## Статус
Выполнено.

## Выполненные работы

- Обновлен `mapper/models.py` — добавлен `ObjectType` как str-совместимый `Enum`:
  - `FILE = "file"`
  - `DIRECTORY = "directory"`
  - `FILE_CHUNK = "file_chunk"`
  - `SUMMARY_GROUP = "summary_group"`
  - `PROJECT = "project"`
- Создан тестовый файл `tests/unit/test_models_object_types.py` — проверки:
  - наличие всех пяти значений,
  - соответствие строковых литералов,
  - str-совместимость (`ObjectType.FILE == "file"`),
  - JSON-сериализация как строка.

Сторонние библиотеки не импортированы; type hints использованы в публичном интерфейсе.

## Проверка

- `python -m pytest tests/unit/test_models_object_types.py -q` — 4 passed.

## Примечания

- Задача выполнена для `TASK-004.md`; изменены лишь разрешённые файлы `mapper/models.py` и `tests/unit/test_models_object_types.py`.
