from dataclasses import asdict, FrozenInstanceError
from datetime import datetime

import pytest

from mapper.models import (
    AnalysisResult,
    AnalysisTask,
    ObjectType,
    ResearchObject,
    RunStatistics,
    TaskStatus,
)


def test_research_object_created_with_valid_values() -> None:
    obj = ResearchObject(
        relative_path="src/main.py",
        object_type=ObjectType.FILE,
        parent_path="src",
        size_bytes=123,
        is_readable=True,
        is_excluded=False,
        exclusion_reason=None,
        content_hash="abc123",
    )
    assert obj.relative_path == "src/main.py"
    assert obj.object_type == ObjectType.FILE
    assert obj.parent_path == "src"
    assert obj.size_bytes == 123
    assert obj.is_readable is True
    assert obj.is_excluded is False
    assert obj.exclusion_reason is None
    assert obj.content_hash == "abc123"


def test_research_object_is_immutable() -> None:
    obj = ResearchObject(
        relative_path="src/main.py",
        object_type=ObjectType.FILE,
        parent_path="src",
        size_bytes=123,
        is_readable=True,
        is_excluded=False,
        exclusion_reason=None,
        content_hash="abc123",
    )
    with pytest.raises(FrozenInstanceError):
        obj.relative_path = "other"


def test_analysis_task_created_with_valid_values() -> None:
    task = AnalysisTask(
        object_path="src/main.py",
        object_type=ObjectType.FILE,
        status=TaskStatus.PENDING,
        attempts=1,
        error="some error",
    )
    assert task.object_path == "src/main.py"
    assert task.object_type == ObjectType.FILE
    assert task.status == TaskStatus.PENDING
    assert task.attempts == 1
    assert task.error == "some error"


def test_analysis_task_defaults() -> None:
    task = AnalysisTask(
        object_path="src/main.py",
        object_type=ObjectType.FILE,
        status=TaskStatus.PENDING,
    )
    assert task.attempts == 0
    assert task.error is None


def test_analysis_result_created_with_valid_values() -> None:
    now = datetime(2024, 1, 1, 12, 0, 0)
    result = AnalysisResult(
        object_path="src/main.py",
        object_type=ObjectType.FILE,
        description="description",
        input_hash="hash",
        prompt_version="v1",
        model_id="model-1",
        generation_fingerprint="fp",
        server_profile="profile",
        created_at=now,
        updated_at=now,
        duration_seconds=1.5,
        prompt_tokens=None,
        completion_tokens=None,
        reasoning_tokens=None,
    )
    assert result.object_path == "src/main.py"
    assert result.object_type == ObjectType.FILE
    assert result.description == "description"
    assert result.input_hash == "hash"
    assert result.prompt_version == "v1"
    assert result.model_id == "model-1"
    assert result.generation_fingerprint == "fp"
    assert result.server_profile == "profile"
    assert result.created_at == now
    assert result.updated_at == now
    assert result.duration_seconds == 1.5


def test_analysis_result_stores_none_in_token_fields() -> None:
    now = datetime(2024, 1, 1, 12, 0, 0)
    result = AnalysisResult(
        object_path="src/main.py",
        object_type=ObjectType.FILE,
        description="description",
        input_hash="hash",
        prompt_version="v1",
        model_id="model-1",
        generation_fingerprint="fp",
        server_profile="profile",
        created_at=now,
        updated_at=now,
        duration_seconds=1.5,
        prompt_tokens=None,
        completion_tokens=None,
        reasoning_tokens=None,
    )
    assert result.prompt_tokens is None
    assert result.completion_tokens is None
    assert result.reasoning_tokens is None


def test_run_statistics_defaults_are_zero_and_pending() -> None:
    stats = RunStatistics()
    assert stats.files_discovered == 0
    assert stats.files_excluded == 0
    assert stats.files_analyzed == 0
    assert stats.files_cached == 0
    assert stats.directories_analyzed == 0
    assert stats.model_requests == 0
    assert stats.prompt_tokens == 0
    assert stats.completion_tokens == 0
    assert stats.errors == 0
    assert stats.status == "pending"


def test_run_statistics_created_with_valid_values() -> None:
    stats = RunStatistics(
        files_discovered=10,
        files_excluded=2,
        files_analyzed=8,
        files_cached=1,
        directories_analyzed=3,
        model_requests=12,
        prompt_tokens=100,
        completion_tokens=200,
        errors=1,
        status="completed",
    )
    assert stats.files_discovered == 10
    assert stats.files_excluded == 2
    assert stats.files_analyzed == 8
    assert stats.files_cached == 1
    assert stats.directories_analyzed == 3
    assert stats.model_requests == 12
    assert stats.prompt_tokens == 100
    assert stats.completion_tokens == 200
    assert stats.errors == 1
    assert stats.status == "completed"


def test_asdict_serialization_works() -> None:
    now = datetime(2024, 1, 1, 12, 0, 0)
    obj = ResearchObject(
        relative_path="src/main.py",
        object_type=ObjectType.FILE,
        parent_path="src",
        size_bytes=123,
        is_readable=True,
        is_excluded=False,
        exclusion_reason=None,
        content_hash="abc123",
    )
    assert asdict(obj)["relative_path"] == "src/main.py"

    task = AnalysisTask(
        object_path="src/main.py",
        object_type=ObjectType.FILE,
        status=TaskStatus.PENDING,
        attempts=1,
        error="some error",
    )
    assert asdict(task)["attempts"] == 1

    result = AnalysisResult(
        object_path="src/main.py",
        object_type=ObjectType.FILE,
        description="description",
        input_hash="hash",
        prompt_version="v1",
        model_id="model-1",
        generation_fingerprint="fp",
        server_profile="profile",
        created_at=now,
        updated_at=now,
        duration_seconds=1.5,
        prompt_tokens=None,
        completion_tokens=None,
        reasoning_tokens=None,
    )
    assert asdict(result)["prompt_tokens"] is None

    stats = RunStatistics(files_discovered=10)
    assert asdict(stats)["files_discovered"] == 10
