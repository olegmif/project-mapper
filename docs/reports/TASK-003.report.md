# Отчёт по TASK-003 — настройка pyproject.toml

## Статус
Выполнено.

## Выполненные работы

- Создан/перезаписан `pyproject.toml`:
  - build-system: setuptools (`setuptools>=61`, `setuptools.build_meta`).
  - project: `name = "mapper"`, `version = "0.1.0"`, `requires-python = ">=3.11"`,
    `dependencies = ["httpx"]`.
  - optional-dependencies: `dev = ["pytest"]`.
  - `mapper = "run:main"` как точка входа консольной команды.
  - setuptools: пакет `mapper` и топ-level модуль `run.py` включены в дистрибутив
    (`packages = ["mapper"]`, `py-modules = ["run"]`).
  - pytest: `testpaths = ["tests"]`.
- Создан `tests/unit/test_packaging.py` с четырьмя тестами:
  - `test_pyproject_parses_as_toml` — `pyproject.toml` валидный TOML.
  - `test_requires_python_is_at_least_3_11` — `requires-python` содержит `>=3.11`.
  - `test_httpx_dependency_declared` — зависимости содержат `httpx`.
  - `test_pytest_finds_tests_directory` — `testpaths` включает `tests` и каталог `tests` существен.

Исходные файлы проекта не изменены; иные зависимости не добавлены.

## Проверка

- `pip install -e .` — успешно (editable wheel собран и установлен).
- `pip install ".[dev]"` — pytest 9.2.0 установлен.
- `python -m pytest tests/unit/test_packaging.py -q` — 4 passed.
- `python -m pytest --collect-only -q` — 4 теста собраны без ошибок конфигурации.
- `python -c "from run import main; print(main([]))"` — `0`.

## Примечания

- Задача была выполнена для `TASK-003.md`; файлы, разрешённые в ТЗ, не изменялись сверх требуемых.
