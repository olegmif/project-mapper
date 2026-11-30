# TASK-011 Реализовать модели конфигурации

## Статус
pending

## Зависимости
TASK-004
TASK-006

## Цель
Определить типизированные модели конфигурации приложения, описывающие все настраиваемые параметры: подключение к серверу, профили, параметры генерации, бюджеты контекста, настройки сканирования, исключения, отчёты, выполнение.

## Разрешённые файлы
`project_mapper/config.py`
`tests/unit/test_config_models.py`
`docs/tasks/TASK-004.md`
`docs/tasks/TASK-006.md`

## Публичный интерфейс
```python
from dataclasses import dataclass, field
from typing import Any

@dataclass(frozen=True)
class GenerationSettings:
    temperature: float = 0.1
    top_p: float | None = None
    max_tokens: int = 1024
    seed: int | None = None
    stop: list[str] | None = None
    stream: bool = False
    extra_body: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class ProfileSettings:
    base_url: str
    model: str | None
    api_key_env: str | None
    headers: dict[str, str]
    context_size: int
    system_prompt_reserve: int
    chat_template_reserve: int
    output_token_reserve: int
    max_file_tokens: int
    max_summary_tokens: int
    connect_timeout_seconds: float
    read_timeout_seconds: float
    generation: GenerationSettings
    extra_body: dict[str, Any]

@dataclass(frozen=True)
class AnalysisSettings:
    max_file_description_words: int
    max_directory_description_words: int
    max_project_description_words: int
    stage_overrides: dict[str, GenerationSettings]

@dataclass(frozen=True)
class ExecutionSettings:
    max_retries: int
    timeout_seconds: float
    connect_timeout_seconds: float
    report_every: int
    parallel_requests: int

@dataclass(frozen=True)
class OutputSettings:
    map_path: str
    overview_path: str
    generate_overview: bool

@dataclass(frozen=True)
class ScanSettings:
    include: list[str]
    exclude: list[str]
    disable_default_excludes: bool
    follow_symlinks: bool

@dataclass(frozen=True)
class AppConfig:
    default_profile: str | None
    profiles: dict[str, ProfileSettings]
    analysis: AnalysisSettings
    execution: ExecutionSettings
    output: OutputSettings
    scan: ScanSettings
```

## Требования
- Использовать `dataclasses` из стандартной библиотеки.
- Использовать `frozen=True` для иммутабельности там, где это уместно.
- Использовать `field(default_factory=...)` для изменяемых значений по умолчанию.
- Использовать type hints для всех полей.
- Не включать логику загрузки, валидации или объединения в этот модуль — только модели данных.
- Не использовать внешние зависимости.
- Обеспечить возможность создания экземпляров с частичными значениями через значения по умолчанию.

## Тесты
- Создание `GenerationSettings` с значениями по умолчанию.
- Создание `GenerationSettings` с явными значениями.
- Иммутабельность `GenerationSettings`.
- Создание `ProfileSettings` с обязательными полями.
- Создание `AppConfig` с несколькими профилями.
- Значения по умолчанию для `ScanSettings`.
- `extra_body` не разделяется между экземплярами (default_factory).
- `stop` не разделяется между экземплярами (default_factory).

## Критерии приёмки
- Все модели определены.
- Все тесты проходят.
- Модуль импортируется без побочных эффектов.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_models.py -q
```