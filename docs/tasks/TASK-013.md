# TASK-013 Реализовать загрузку JSON-конфигурации

## Статус
pending

## Зависимости
TASK-011
TASK-012

## Цель
Реализовать чтение конфигурации из JSON-файла и преобразование её в AppConfig.

## Разрешённые файлы
- `mapper/config.py`
- `tests/unit/test_config_load_json.py`
- `tests/fixtures/config_valid.json`
- `tests/fixtures/config_minimal.json`
- `docs/tasks/TASK-011.md`
- `docs/tasks/TASK-012.md`

## Публичный интерфейс
```python
from pathlib import Path

class ConfigError(Exception):
    ...

def load_config_file(path: Path) -> AppConfig:
    ...
```

## Требования
- Использовать json из стандартной библиотеки.
- Принимать Path.
- При отсутствии файла выбрасывать `ConfigError` с понятным сообщением.
- При некорректном JSON выбрасывать `ConfigError`.
- При неизвестных полях — игнорировать.  
- Отсутствующие поля заполнять значениями по умолчанию из `build_default_config()`.
- Не выполнять валидацию семантики.
- Не использовать внешние зависимости.
- Использовать type hints.

## Тесты
- Загрузка минимального конфигурационного файла.
- Загрузка полного конфигурационного файла.
- Отсутствующий файл → `ConfigError`.
- Некорректный JSON → `ConfigError`.
- Отсутствующие поля заполняются значениями по умолчанию.
- Вложенные структуры (`profiles`, `generation`, `extra_body`) корректно преобразуются.
- Неизвестные поля не приводят к ошибке.
- Возвращается `AppConfig`.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Ошибки типизированы.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_load_json.py -q
````
