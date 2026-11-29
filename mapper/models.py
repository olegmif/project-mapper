from enum import Enum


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
