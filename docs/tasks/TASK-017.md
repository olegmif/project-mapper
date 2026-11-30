# TASK-017 Реализовать настройки генерации

## Статус
pending

## Зависимости
TASK-011

## Цель
Реализовать извлечение и нормализацию параметров генерации из профиля с учётом переопределений.

## Разрешённые файлы
`mapper/config.py`
`tests/unit/test_config_generation.py`
`docs/tasks/TASK-011.md`

## Публичный интерфейс
```python
def build_generation_settings(
    profile: ProfileSettings,
    stage: str,
    analysis: AnalysisSettings,
) -> GenerationSettings:
    ...
```

## Требования
- Базовые значения брать из `profile.generation`.
- Если для этапа `stage` задано переопределение в `analysis.stage_overrides`, объединить с базовыми.
- `max_tokens` должен быть положительным.
- `temperature` в диапазоне `[0.0, 2.0]`.
- `top_p` в диапазоне `(0.0, 1.0]`, если задан.
- `stream` — булево.
- Не выполнять сетевые запросы.
- Не изменять входные объекты.
- Использовать type hints.

## Тесты
- Базовые настройки без переопределений.
- Переопределение `max_tokens` для этапа.
- Переопределение `temperature` для этапа.
- Неизвестный этап → базовые настройки.
- Некорректный `temperature` → `ConfigError`.
- Некорректный `max_tokens` → `ConfigError`.
- Некорректный `top_p` → `ConfigError`.
- Входные объекты не мутируются.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Валидация диапазонов выполнена.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_generation.py -q
```
