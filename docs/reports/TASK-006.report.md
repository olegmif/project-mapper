# Отчёт по TASK-006 — создание модели данных

## Статус
Выполнено.

## Выполненные работы

- В `mapper/models.py` добавлены dataclass-модели объекта исследования, задачи, результата и статистики:
  - `ResearchObject` — иммутабельный (`@dataclass(frozen=True)`); поля: `relative_path`, `object_type`, `parent_path`, `size_bytes`, `is_readable`, `is_excluded`, `exclusion_reason`, `content_hash`.
  - `AnalysisTask` — поля: `object_path`, `object_type`, `status`, `attempts` (по умолчанию `0`), `error` (по умолчанию `None`).
  - `AnalysisResult` — поля: `object_path`, `object_type`, `description`, `input_hash`, `prompt_version`, `model_id`, `generation_fingerprint`, `server_profile`, `created_at`, `updated_at`, `duration_seconds`, `prompt_tokens`, `completion_tokens`, `reasoning_tokens` (токены могут быть `None`).
  - `RunStatistics` — поля: `files_discovered`, `files_excluded`, `files_analyzed`, `files_cached`, `directories_analyzed`, `model_requests`, `prompt_tokens`, `completion_tokens`, `errors` (по умолчанию `0`), `status` (по умолчанию `"pending"`).
- Перечисления `ObjectType` и `TaskStatus` (TASK-004, TASK-005) оставлены без изменений.
- Использованы stdlib: `dataclasses`, `datetime`, `pathlib`; type hints; без сторонних библиотек.

## Проверка

- `python -m pytest tests/unit/test_models_dataclasses.py -q` — 9 passed.
  - Все dataclass'ы создаются с валидными значениями.
  - `ResearchObject` неизменяем (присваивание вызывает `FrozenInstanceError`).
  - Значения по умолчанию `RunStatistics` равны нулю / `"pending"`.
  - `AnalysisResult` корректно хранит `None` в токен-полях.
  - Сериализация через `dataclasses.asdict` работает.

## Примечания

- Публичный интерфейс в ТЗ указывает `project_mapper.models`, но в репозитории пакет называется `mapper`; импорты выполняются как `from mapper.models import ...`, что соответствует существующим тестам.
- Файл `docs/tasks/TASK-006.md` не изменялся.
