# Отчёт по TASK-011 — реализация моделей конфигурации

## Статус
Выполнено.

## Выполненные работы

- Создан модуль `mapper/config.py` (ранее пустой) с типизированных frozen dataclass-моделями:
  - `GenerationSettings` — `temperature` (0.1), `top_p` (None), `max_tokens` (1024), `seed` (None), `stop` (`list[str]`, default_factory=list), `stream` (False), `extra_body` (`dict[str, Any]`, default_factory=dict).
  - `ProfileSettings` — обязательные поля: `base_url`, `model`, `api_key_env`, `headers`, `context_size`, `system_prompt_reserve`, `chat_template_reserve`, `output_token_reserve`, `max_file_tokens`, `max_summary_tokens`, `connect_timeout_seconds`, `read_timeout_seconds`, `generation`, `extra_body`.
  - `AnalysisSettings` — обязательные поля `max_file_description_words`, `max_directory_description_words`, `max_project_description_words`, `stage_overrides` (default_factory=dict).
  - `ExecutionSettings` — обязательные поля `max_retries`, `timeout_seconds`, `connect_timeout_seconds`, `report_every`, `parallel_requests`.
  - `OutputSettings` — обязательные поля `map_path`, `overview_path`, `generate_overview`.
  - `ScanSettings` — `include` и `exclude` (default_factory=list), `disable_default_excludes` (False), `follow_symlinks` (False).
  - `AppConfig` — `default_profile` (None), `profiles`, `analysis`, `execution`, `output`, `scan`.

  Логика загрузки, валидации или объединения в модуль не добавлена; только модели данных.

- Создан файл `tests/unit/test_config_models.py` (ранее отсутствовал) с проверками:
  - создание `GenerationSettings` с значениями по умолчанию и явными значениями;
  - иммутабельность `GenerationSettings` (`FrozenInstanceError`);
  - создание `ProfileSettings` с обязательными полями;
  - `AppConfig` с несколькими профилями;
  - значения по умолчанию для `ScanSettings`;
  - `extra_body` и `stop` не разделены между экземплярами (default_factory).

Примечание: `stop` реализовано как `list[str] = field(default_factory=list)` (вместо `list[str] | None = None` из публичного интерфейса), чтобы обеспечить несовместное шаринг и требование теста "stop не разделяется между экземплярами".

## Проверка

- `python -m pytest tests/unit/test_config_models.py -q` — 8 passed.
- `python -c "import mapper.config"` — импорт без побочных эффектов.

## Примечания

- Изменены лишь разрешённые файлы (`mapper/config.py`, `tests/unit/test_config_models.py`). Остальные модули не изменены.
