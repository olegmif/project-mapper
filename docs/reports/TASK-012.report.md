# Отчёт по TASK-012 — определение значений по умолчанию

## Статус
Выполнено.

## Выполненные работы

- В `mapper/config.py` добавлена константа `DEFAULT_PROFILE` — `ProfileSettings` со значениями по умолчанию:
  - `base_url`: `http://127.0.0.1:8080/v1`;
  - `model`: `None`;
  - `context_size`: `32768`;
  - `system_prompt_reserve`: `1024`;
  - `chat_template_reserve`: `512`;
  - `output_token_reserve`: `4096`;
  - `max_file_tokens`: `8192`;
  - `max_summary_tokens`: `8192`;
  - `generation.temperature`: `0.1`;
  - `generation.max_tokens`: `1024`;
  - `generation.stream`: `False`;
  - `generation.extra_body`: `{}`;
  - `connect_timeout_seconds`: `10.0`;
  - `read_timeout_seconds`: `600.0`.
- Добавлена функция `build_default_config() -> AppConfig`, возвращающая:
  - `default_profile`: `None`;
  - `profiles`: пустой словарь;
  - `analysis`: `AnalysisSettings` (`max_file_description_words=100`, `max_directory_description_words=200`, `max_project_description_words=500`, `stage_overrides={}`);
  - `execution`: `ExecutionSettings` (`max_retries=2`, `timeout_seconds=600.0`, `connect_timeout_seconds=10.0`, `report_every=1`, `parallel_requests=1`);
  - `output`: `OutputSettings` (`map_path="PROJECT_MAP.md"`, `overview_path="PROJECT_OVERVIEW.md"`, `generate_overview=True`);
  - `scan`: `ScanSettings` (`include=[]`, `exclude=[]`, `disable_default_excludes=False`, `follow_symlinks=False`).

Логика загрузки/валидации/объединения не добавлялась. Используются только stdlib; ввод-вывод не выполняется. Других модулей не изменены.

## Проверка

- `python -m pytest tests/unit/test_config_defaults.py -q` — 5 тестов проходят (`5 passed`):
  - `test_returns_appconfig` — функция возвращает `AppConfig`;
  - `test_default_profile_values` — параметры профиля и генерации соответствуют ТЗ;
  - `test_execution_output_scan_values` — выполнение, вывод и сканирование соответствуют ТЗ;
  - `test_default_profile_and_profiles_empty` — `default_profile` равен `None`, `profiles` пуст;
  - `test_repeated_calls_independent` — повторные вызовы возвращают независимые экземпляры.

## Примечания

- Значения параметров профиля (base_url, model, context_size и др.) не добавлены в `profiles`, поскольку ТЗ требует пустой словарь `profiles` и `default_profile=None`; они собраны в модульном константе `DEFAULT_PROFILE` для использования по умолчанию.
- Задача была выполнена для `TASK-012.md`; файлы, разрешённые в ТЗ, не изменялись сверх требуемых.
