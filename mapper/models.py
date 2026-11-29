from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path


class ObjectType(str, Enum):
    FILE = "file"
    DIRECTORY = "directory"
    FILE_CHUNK = "file_chunk"
    SUMMARY_GROUP = "summary_group"
    PROJECT = "project"


class TaskStatus(str, Enum):
    PENDING: str = "pending"
    PROCESSING: str = "processing"
    COMPLETED: str = "completed"
    FAILED: str = "failed"
    SKIPPED: str = "skipped"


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
