# TASK-020 Реализовать настройки отдельных этапов анализа

## Статус
pending

## Зависимости
TASK-011
TASK-017

## Цель
Реализовать поддержку переопределения параметров генерации для отдельных этапов: file, file_chunk, directory, summary_group, project.

## Разрешённые файлы
- `mapper/config.py`
- `tests/unit/test_config_stage_overrides.py`
- `docs/tasks/TASK-011.md`
- `docs/tasks/TASK-017.md`

## Публичный интерфейс
```python
SUPPORTED_STAGES: frozenset[str]

def build_stage_generation(
    profile: ProfileSettings,
    analysis: AnalysisSettings,
    stage: str,
) -> GenerationSettings:
    ...
```

## Требования
- `SUPPORTED_STAGES = {"file", "file_chunk", "directory", "summary_group", "project"}`.
- Неизвестный этап → `ConfigError`.
- Переопределения из `analysis.stage_overrides[stage]` объединяются с базовыми настройками профиля.
- Переопределение может задавать любое подмножество полей `GenerationSettings`.
- Не изменять входные объекты.
- Использовать type hints.

## Тесты
- Каждый поддерживаемый этап возвращает настройки.
- Неизвестный этап → `ConfigError`.
- Переопределение `max_tokens` для `project`.
- Переопределение `temperature` для `file`.
- Переопределение `extra_body` для `file_chunk`.
- Отсутствие переопределения → базовые настройки.
- Входные объекты не мутируются.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Все этапы поддержаны.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_stage_overrides.py -q
```
