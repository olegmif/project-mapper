import json

from mapper.models import ObjectType


def test_all_five_values_present():
    assert set(ObjectType.__members__) == {
        "FILE",
        "DIRECTORY",
        "FILE_CHUNK",
        "SUMMARY_GROUP",
        "PROJECT",
    }


def test_values_match_string_literals():
    assert ObjectType.FILE.value == "file"
    assert ObjectType.DIRECTORY.value == "directory"
    assert ObjectType.FILE_CHUNK.value == "file_chunk"
    assert ObjectType.SUMMARY_GROUP.value == "summary_group"
    assert ObjectType.PROJECT.value == "project"


def test_str_compatibility():
    assert ObjectType.FILE == "file"


def test_serializes_to_json_as_string():
    assert json.dumps(ObjectType.FILE) == "\"file\""
