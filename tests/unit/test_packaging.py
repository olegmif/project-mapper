import tomllib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_pyproject() -> dict:
    with (PROJECT_ROOT / "pyproject.toml").open("rb") as fh:
        return tomllib.load(fh)


def test_pyproject_parses_as_toml():
    data = load_pyproject()
    assert isinstance(data, dict)
    assert "project" in data


def test_requires_python_is_at_least_3_11():
    data = load_pyproject()
    requires_python = data["project"]["requires-python"]
    assert ">=3.11" in requires_python


def test_httpx_dependency_declared():
    data = load_pyproject()
    dependencies = data["project"]["dependencies"]
    assert "httpx" in dependencies


def test_pytest_finds_tests_directory():
    data = load_pyproject()
    testpaths = data["tool"]["pytest"]["ini_options"]["testpaths"]
    assert "tests" in testpaths
    assert (PROJECT_ROOT / "tests").is_dir()
