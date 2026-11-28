# TASK-006. Создать модели данных
Статус
pending

Зависимости
TASK-004

TASK-005

Цель
Определить dataclass-модели объекта исследования, задачи, результата и статистики, которые станут контрактом между сканером, хранилищем, анализатором и отчётом.

Разрешённые файлы
project_mapper/models.py

tests/unit/test_models_dataclasses.py

Публичный интерфейс
python
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from project_mapper.models import ObjectType, TaskStatus

@dataclass(frozen=True)
class ResearchObject:
    relative_path: str
    object_type: ObjectType
    parent_path: str | None
    size_bytes: int | None
    is_readable: bool
    is_excluded: bool
    exclusion_reason: str | None
    content_hash: str | None

@dataclass
class AnalysisTask:
    object_path: str
    object_type: ObjectType
    status: TaskStatus
    attempts: int = 0
    error: str | None = None

@dataclass
class AnalysisResult:
    object_path: str
    object_type: ObjectType
    description: str
    input_hash: str
    prompt_version: str
    model_id: str
    generation_fingerprint: str
    server_profile: str
    created_at: datetime
    updated_at: datetime
    duration_seconds: float
    prompt_tokens: int | None
    completion_tokens: int | None
    reasoning_tokens: int | None

@dataclass
class RunStatistics:
    files_discovered: int = 0
    files_excluded: int = 0
    files_analyzed: int = 0
    files_cached: int = 0
    directories_analyzed: int = 0
    model_requests: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    errors: int = 0
    status: str = "pending"
Требования
Использовать dataclasses.dataclass.

ResearchObject — иммутабельный (frozen=True).

Поля соответствуют требованиям ТЗ (раздел 18): путь, тип, родитель, размер, читаемость, исключение и причина, хеш.

AnalysisResult содержит версию промпта, идентификатор модели, fingerprint конфигурации, профиль сервера, токены (в т.ч. reasoning).

RunStatistics содержит поля из примера статистики ТЗ (раздел 20).

Использовать type hints.

Не импортировать сторонние библиотеки.

Не добавлять поля, отсутствующие в ТЗ.

Тесты
Все dataclass'ы создаются с валидными значениями.

ResearchObject неизменяем (попытка присваивания вызывает FrozenInstanceError).

Значения по умолчанию RunStatistics равны нулю / "pending".

AnalysisResult корректно хранит None в токен-полях.

Сериализация через dataclasses.asdict работает.

Критерии приёмки
Модели импортируются.

Поля соответствуют ТЗ.

Тесты проходят.

Команда проверки
bash
python -m pytest tests/unit/test_models_dataclasses.py -q
