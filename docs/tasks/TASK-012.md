# TASK-012 Определить значения по умолчанию

## Статус
pending

## Зависимости
TASK-011

## Цель
Реализовать функцию построения конфигурации по умолчанию, пригодной для запуска без конфигурационного файла.

## Разрешённые файлы
`mapper/config.py`
`tests/unit/test_config_defaults.py`
`docs/tasks/TASK-011.md`

## Публичный интерфейс
```python
def build_default_config() -> AppConfig:
    ...
```

## Требования
- `base_url` по умолчанию: http://127.0.0.1:8080/v1.
- `model` по умолчанию: None (требует выбора).
- `context_size` по умолчанию: 32768.
- `system_prompt_reserve`: 1024.
- `chat_template_reserve`: 512.
- `output_token_reserve`: 4096.
- `max_file_tokens`: 8192.
- `max_summary_tokens`: 8192.
- `generation.temperature`: 0.1.
- `generation.max_tokens`: 1024.
- `generation.stream`: False.
- `execution.max_retries`: 2.
- `execution.timeout_seconds`: 600.
- `execution.connect_timeout_seconds`: 10.
- `execution.report_every`: 1.
- `execution.parallel_requests`: 1.
- `output.map_path`: PROJECT_MAP.md.
- `output.overview_path`: PROJECT_OVERVIEW.md.
- `output.generate_overview`: True.
- `scan.include`: пустой список.
- `scan.exclude`: пустой список (пользовательские; стандартные исключения — отдельно).
- `scan.disable_default_excludes`: False.
- `scan.follow_symlinks`: False.
- `default_profile`: None.
- `profiles`: пустой словарь.
- Не использовать внешние зависимости.
- Не выполнять ввод-вывод.

## Тесты
- Функция возвращает `AppConfig`.
- Все значения соответствуют ожидаемым.
- `profiles` пуст.
- `default_profile` равен None.
- Повторный вызов возвращает независимые экземпляры (изменение одного не влияет на другой).
- `generation.extra_body` пуст.

## Критерии приёмки
- Функция реализована.
- Все тесты проходят.
- Значения соответствуют ТЗ.
- Другие модули не изменены.

## Команда проверки
```bash
python -m pytest tests/unit/test_config_defaults.py -q
```
