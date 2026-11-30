# Отчёт по TASK-014 — именованные профили

## Статус
Выполнено.

## Выполненные работы

- Реализована функция `select_profile` в `mapper/config.py`:
  - `select_profile(config: AppConfig, profile_name: str | None) -> ProfileSettings`.
  - Если `profile_name` указан — возвращает соответствующий профиль, иначе `ConfigError` с перечислением доступных профилей.
  - Если `profile_name` не указан и задан `default_profile` — возвращает его, иначе `ConfigError` с перечислением доступных.
  - Если `profile_name` не указан, `default_profile` не задан, и в `profiles` ровно один профиль — возвращает его.
  - Если профилей несколько и выбор неоднозначен — `ConfigError` с перечислением доступных профилей.
  - Если `profiles` пуст — `ConfigError`.
  - `AppConfig` не изменяется; используется `type hints`.
- Создан файл `tests/unit/test_config_profiles.py` с тестами:
  - Выбор явно указанного профиля.
  - Выбор профиля по умолчанию.
  - Выбор единственного профиля.
  - Несколько профилей без выбора → `ConfigError`.
  - Несуществующий профиль → `ConfigError`.
  - Пустой `profiles` → `ConfigError`.
  - Возвращается `ProfileSettings`.

Другие модули не изменялись.

## Проверка

- `python -m pytest tests/unit/test_config_profiles.py -q` — 7 passed.

## Примечания

- Задача выполнена в рамках `TASK-014.md`; изменены только разрешённые файлы.
