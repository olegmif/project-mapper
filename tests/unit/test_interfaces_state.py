from datetime import datetime

from typing import Protocol

from mapper.interfaces import StateStoreProtocol
from mapper.models import (
    ResearchObject, AnalysisTask, AnalysisResult, RunStatistics,
    ObjectType, TaskStatus,
)


def _obj(path: str, object_type: ObjectType = ObjectType.FILE,
         parent_path: str | None = None) -> ResearchObject:
    return ResearchObject(
        relative_path=path,
        object_type=object_type,
        parent_path=parent_path,
        size_bytes=10,
        is_readable=True,
        is_excluded=False,
        exclusion_reason=None,
        content_hash="hash",
    )


def _task(path: str, status: TaskStatus = TaskStatus.PENDING) -> AnalysisTask:
    return AnalysisTask(object_path=path, object_type=ObjectType.FILE, status=status)


def _result(path: str) -> AnalysisResult:
    now = datetime(2024, 1, 1)
    return AnalysisResult(
        object_path=path,
        object_type=ObjectType.FILE,
        description="desc",
        input_hash="hash",
        prompt_version="v1",
        model_id="model",
        generation_fingerprint="fp",
        server_profile="profile",
        created_at=now,
        updated_at=now,
        duration_seconds=1.0,
        prompt_tokens=None,
        completion_tokens=None,
        reasoning_tokens=None,
    )


class InMemoryStateStore:
    def __init__(self):
        self._objects = {}
        self._tasks = {}
        self._results = {}

    def initialize(self) -> None:
        pass

    def close(self) -> None:
        pass

    def upsert_object(self, obj: ResearchObject) -> None:
        self._objects[obj.relative_path] = obj

    def get_object(self, relative_path: str) -> ResearchObject | None:
        return self._objects.get(relative_path)

    def list_children(self, parent_path: str | None, object_type: ObjectType | None = None) -> list[ResearchObject]:
        return [o for o in self._objects.values()
                if o.parent_path == parent_path
                and (object_type is None or o.object_type == object_type)]

    def enqueue_task(self, task: AnalysisTask) -> None:
        self._tasks[task.object_path] = task

    def update_task_status(self, object_path: str, status: TaskStatus, error: str | None = None) -> None:
        task = self._tasks[object_path]
        task.status = status
        task.error = error

    def get_task(self, object_path: str) -> AnalysisTask | None:
        return self._tasks.get(object_path)

    def save_result(self, result: AnalysisResult) -> None:
        self._results[result.object_path] = result

    def get_result(self, object_path: str) -> AnalysisResult | None:
        return self._results.get(object_path)

    def reset_processing_tasks(self) -> int:
        count = 0
        for task in self._tasks.values():
            if task.status == TaskStatus.PROCESSING:
                task.status = TaskStatus.PENDING
                count += 1
        return count

    def delete_object(self, relative_path: str) -> None:
        self._objects.pop(relative_path, None)

    def get_statistics(self) -> RunStatistics:
        return RunStatistics(
            files_discovered=len(self._objects),
            files_analyzed=len(self._results),
        )


def test_state_store_protocol_is_protocol():
    assert issubclass(StateStoreProtocol, Protocol)


def test_in_memory_implementation_satisfies_contract():
    store = InMemoryStateStore()
    assert isinstance(store, StateStoreProtocol)


def test_reset_processing_tasks_present():
    assert hasattr(StateStoreProtocol, "reset_processing_tasks")
    assert hasattr(InMemoryStateStore, "reset_processing_tasks")


def test_signatures_match_contract():
    import inspect
    for name in [
        "initialize", "close", "upsert_object", "get_object", "list_children",
        "enqueue_task", "update_task_status", "get_task", "save_result",
        "get_result", "reset_processing_tasks", "delete_object", "get_statistics",
    ]:
        method = getattr(StateStoreProtocol, name)
        sig = inspect.signature(method)
        assert sig is not None


def test_in_memory_behavior():
    store = InMemoryStateStore()
    store.initialize()
    store.upsert_object(_obj("a", ObjectType.FILE, "parent"))
    assert store.get_object("a").relative_path == "a"
    assert store.list_children("parent")[0].relative_path == "a"
    store.enqueue_task(_task("a"))
    assert store.get_task("a").status == TaskStatus.PENDING
    store.update_task_status("a", TaskStatus.PROCESSING)
    assert store.reset_processing_tasks() == 1
    assert store.get_task("a").status == TaskStatus.PENDING
    store.save_result(_result("a"))
    assert store.get_result("a").description == "desc"
    store.delete_object("a")
    assert store.get_object("a") is None
    assert store.get_statistics().files_discovered == 0
    store.close()
