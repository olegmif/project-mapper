import json

from mapper.models import TaskStatus


def test_all_five_statuses_present() -> None:
    assert {status.name for status in TaskStatus} == {
        "PENDING",
        "PROCESSING",
        "COMPLETED",
        "FAILED",
        "SKIPPED",
    }
    assert len(TaskStatus) == 5


def test_string_values_match_spec() -> None:
    assert TaskStatus.PENDING.value == "pending"
    assert TaskStatus.PROCESSING.value == "processing"
    assert TaskStatus.COMPLETED.value == "completed"
    assert TaskStatus.FAILED.value == "failed"
    assert TaskStatus.SKIPPED.value == "skipped"


def test_pending_equals_string() -> None:
    assert TaskStatus.PENDING == "pending"


def test_json_serialization_yields_string() -> None:
    assert json.dumps(TaskStatus.PENDING) == "\"pending\""
    assert json.dumps(TaskStatus.PROCESSING) == "\"processing\""
    assert json.dumps(TaskStatus.COMPLETED) == "\"completed\""
    assert json.dumps(TaskStatus.FAILED) == "\"failed\""
    assert json.dumps(TaskStatus.SKIPPED) == "\"skipped\""
