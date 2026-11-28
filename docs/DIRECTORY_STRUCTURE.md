
project_mapper.py   Точка входа
    pyproject.toml  Конфигурация пакета
    config.example.json Пример настроек
    README.md Документация
    TASKS.md Реестр задач
    ARCHITECTURE.md Архитектурные контракты
    project_mapper/
        __init__.py Пакет
        models.py Модели данных
        interfaces.py Контракты
        config.py Конфигурация
        errors.py Исключения
        scanner.py Обход проекта
        exclusions.py Правила исключений
        security.py Безопасность
        hashing.py Хеширование
        state.py SQLite
        llm_client.py HTTP и SSE
        response_parser.py Разбор ответов
        tokenizer.py Бюджет контекста
        chunker.py Разбиение данных
        prompts.py Шаблоны промптов
        analyzer.py Общий исполнитель
        file_analyzer.py Анализ файлов
        directory_analyzer.py Анализ каталогов
        project_analyzer.py Анализ архитектуры
        summarizer.py Map-Reduce
        metadata.py Разбор манифестов
        incremental.py Инвалидация кеша
        report.py Markdown
        scheduler.py Очередь задач
        runner.py Управление выполнением
        progress.py Прогресс и статистика
        cli.py CLI
    tests/
        unit/
        integration/
        performance/
        fixtures/
