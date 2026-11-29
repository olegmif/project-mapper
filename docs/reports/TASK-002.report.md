# Отчёт по TASK-002 — создание структуры Python-проекта

## Статус
Выполнено.

## Выполненные работы

- Создан пакет `mapper/`:
  - `mapper/__init__.py` — содержит `__version__: str = "0.1.0"`.
- Создана точка входа:
  - `run.py` — функция `main(argv: list[str] | None = None) -> int`, возвращающая `0`;
    запуск: `if __name__ == "__main__": raise SystemExit(main())`.
- Созданы каталоги тестов с `__init__.py`:
  - `tests/__init__.py`
  - `tests/unit/__init__.py`
  - `tests/integration/__init__.py`
  - `tests/performance/__init__.py`
  - `tests/fixtures/__init__.py`

Логика будущих модулей не добавлялась. Поля менялись лишь в перечисленных разрешённых файлах.

## Проверка

- `python -c "import mapper; print(mapper.__version__)"` — выведено `0.1.0`.
- `python -c "import run; print(run.main([]))"` — `0`.
- `python run.py` — код завершения `0` (`exit=0`).
- Импорт тестовых пакетов (`tests`, `tests.unit`, `tests.integration`, `tests.performance`, `tests.fixtures`) — ок.

## Примечания

- Задача была выполнена для `TASK-002.md`; файлы, разрешённые в ТЗ, не изменялись сверх требуемых.
