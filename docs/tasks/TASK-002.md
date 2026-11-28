# TASK-002. Создать структуру Python-проекта
## Статус
pending

## Зависимости
TASK-001

## Цель
Создать минимальную структуру пакета и точку входа, чтобы проект устанавливался, импортировался и был готов к наполнению модулями.

## Разрешённые файлы

- `project_mapper.py`
- `project_mapper/__init__.py`
- `tests/__init__.py`
- `tests/unit/__init__.py`
- `tests/integration/__init__.py`
- `tests/performance/__init__.py`
- `tests/fixtures/__init__.py`

## Публичный интерфейс
python
# project_mapper/__init__.py
__version__: str
python
# project_mapper.py
def main(argv: list[str] | None = None) -> int:
    ...

## Требования
Создать пакет `project_mapper/` с `__init__.py`, содержащим `__version__`.
Создать точку входа `project_mapper.py` с функцией `main(argv) -> int`.
`main` пока возвращает `0` и не выполняет исследования.
В `project_mapper.py` должно быть `if __name__ == "__main__": raise SystemExit(main())`.
Создать каталоги тестов с `__init__.py`.
Не добавлять логику, относящуюся к будущим модулям.
Использовать `type hints`.

## Тесты
- Импорт пакета `project_mapper` работает.
- `project_mapper.__version__` — непустая строка.
- Вызов `main([]`) возвращает `0`.
- Запуск `python project_mapper.py` завершается с кодом `0`.

## Критерии приёмки
- Пакет импортируется.
- Точка входа запускается и возвращает 0.
- Каталоги тестов существуют и импортируются.
- Структура соответствует ТЗ (раздел 31).

## Команда проверки
```bash
python -c "import project_mapper; print(project_mapper.__version__)" && python project_mapper.py; echo "exit=$?"
```

