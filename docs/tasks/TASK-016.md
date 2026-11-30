# TASK-016 Реализовать настройки HTTP-подключения

## Статус
pending

## Зависимости
TASK-011

## Цель
Реализовать извлечение и нормализацию настроек HTTP-подключения из профиля.

## Разрешённые файлы
`mapper/config.py`
`tests/unit/test_config_http.py`
`docs/tasks/TASK-011.md`

## Публичный интерфейс
```python
@dataclass(frozen=True)
class HttpSettings:
    base_url: str
    api_key: str | None
    headers: dict[str, str]
    connect_timeout_seconds: float
    read_timeout_seconds: float

def build_http_settings(profile: ProfileSettings) -> HttpSettings:
    ...
```    

## Требования
- `base_url` нормализовать: убрать завершающий `/`, обеспечить наличие `/v1` не добавлять принудительно (пользователь указывает полный путь).
- `api_key` извлекать из переменной окружения, имя которой задано в `api_key_env`. Если переменная не задана — `api_key=None`.
- `headers` копировать из профиля.
- Таймауты брать из профиля.
- Не выполнять сетевые запросы.
- Не логировать `api_key`.
- Использовать type hints.

## Тесты
- Нормализация `base_url` с завершающим `/`.
- `base_url` без завершающего `/` не изменяется.
- `api_key` извлекается из переменной окружения.
- Отсутствующая переменная окружения → `api_key=None`.
- `headers` копируются.
- Таймауты копируются.
- `api_key` не попадает в `headers` автоматически.
- Возвращается `HttpSettings`.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Секреты не логируются.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_http.py -q
```
