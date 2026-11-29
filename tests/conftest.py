from pathlib import Path

import pytest

from tests.fixtures.fake_llm import FakeLLMClient


@pytest.fixture
def tmp_project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    project.mkdir()
    (project / "src").mkdir()
    (project / "tests").mkdir()
    (project / "README.md").write_text("# project\n")
    (project / "src" / "main.py").write_text("print('hello')\n")
    (project / "tests" / "test_main.py").write_text("def test_main(): pass\n")
    return project


@pytest.fixture
def fake_llm() -> FakeLLMClient:
    return FakeLLMClient()
