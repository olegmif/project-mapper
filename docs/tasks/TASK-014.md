# TASK-014 Реализовать именованные профили

## Статус
pending

## Зависимости
TASK-011
TASK-013

## Цель
Реализовать выбор профиля подключения и генерации из конфигурации.

## Разрешённые файлы
- `mapper/config.py`
- `tests/unit/test_config_profiles.py`
- `docs/tasks/TASK-011.md`
- `docs/tasks/TASK-013.md`

## Публичный интерфейс
```python
def select_profile(config: AppConfig, profile_name: str | None) -> ProfileSettings:
    ...
```    

## Требования
- Если `profile_name` указан — вернуть соответствующий профиль.
- Если `profile_name` не указан и задан `default_profile` — вернуть его.
- Если `profile_name` не указан и `default_profile` не задан, но в `profiles` ровно один профиль — вернуть его.
- Если профилей несколько и выбор неоднозначен — выбросить `ConfigError` с перечислением доступных профилей.
- Если профиль не найден — выбросить `ConfigError` с перечислением доступных.
- Если profiles пуст — выбросить `ConfigError`.
- Не изменять `AppConfig`.
- Использовать type hints.

## Тесты
- Выбор явно указанного профиля.
- Выбор профиля по умолчанию.
- Выбор единственного профиля.
- Несколько профилей без выбора → `ConfigError`.
- Несуществующий профиль → `ConfigError`.
- Пустой `profiles` → `ConfigError`.
- Возвращается `ProfileSettings`.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Ошибки типизированы.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_profiles.py -q
```
