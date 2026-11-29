#!/bin/bash

# Создает первоначальную структуру проекта.
# Предназначен для однократного запуска.

touch run.py
touch pyproject.toml
touch config.example.json
mkdir mapper/
touch mapper/__init__.py
touch mapper/models.py
touch mapper/interfaces.py
touch mapper/config.py
touch mapper/errors.py
touch mapper/scanner.py
touch mapper/exclusions.py
touch mapper/security.py
touch mapper/hashing.py
touch mapper/state.py
touch mapper/llm_client.py
touch mapper/response_parser.py
touch mapper/tokenizer.py
touch mapper/chunker.py
touch mapper/prompts.py
touch mapper/analyzer.py
touch mapper/file_analyzer.py
touch mapper/directory_analyzer.py
touch mapper/project_analyzer.py
touch mapper/summarizer.py
touch mapper/metadata.py
touch mapper/incremental.py
touch mapper/report.py
touch mapper/scheduler.py
touch mapper/runner.py
touch mapper/progress.py
touch mapper/cli.py
mkdir tests/
mkdir tests/unit/
mkdir tests/integration/
mkdir tests/performance/
mkdir tests/fixtures/
