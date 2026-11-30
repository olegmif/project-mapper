import json
from pathlib import Path

import pytest

from mapper.config import AppConfig, ConfigError, load_config_file

FIXTURES = Path(__file__).parent.parent / "fixtures"


def test_load_minimal() -> None:
    config = load_config_file(FIXTURES / "config_minimal.json")
    assert isinstance(config, AppConfig)
    assert config.profiles["default"].base_url == "http://example.com/v1"
    assert config.profiles["default"].context_size == 32768
    assert config.profiles["default"].generation.temperature == 0.1


def test_load_full() -> None:
    config = load_config_file(FIXTURES / "config_valid.json")
    assert isinstance(config, AppConfig)
    assert config.default_profile == "main"
    profile = config.profiles["main"]
    assert profile.base_url == "http://example.com/v1"
    assert profile.model == "gpt-test"
    assert profile.api_key_env == "API_KEY"
    assert profile.headers == {"Authorization": "Bearer token"}
    assert profile.context_size == 8192
    assert profile.system_prompt_reserve == 512
    assert profile.chat_template_reserve == 256
    assert profile.output_token_reserve == 1024
    assert profile.max_file_tokens == 4096
    assert profile.max_summary_tokens == 4096
    assert profile.connect_timeout_seconds == 5.0
    assert profile.read_timeout_seconds == 120.0
    assert profile.generation.temperature == 0.3
    assert profile.generation.top_p == 0.9
    assert profile.generation.max_tokens == 512
    assert profile.generation.seed == 42
    assert profile.generation.stop == ["END"]
    assert profile.generation.stream is True
    assert profile.generation.extra_body == {"foo": "bar"}
    assert profile.extra_body == {"key": "value"}
    assert config.analysis.max_file_description_words == 150
    assert config.analysis.max_directory_description_words == 250
    assert config.analysis.max_project_description_words == 600
    assert config.analysis.stage_overrides["summarize"].temperature == 0.2
    assert config.analysis.stage_overrides["summarize"].max_tokens == 1024
    assert config.execution.max_retries == 3
    assert config.execution.timeout_seconds == 300.0
    assert config.execution.connect_timeout_seconds == 5.0
    assert config.execution.report_every == 2
    assert config.execution.parallel_requests == 2
    assert config.output.map_path == "MAP.md"
    assert config.output.overview_path == "OVERVIEW.md"
    assert config.output.generate_overview is False
    assert config.scan.include == ["src"]
    assert config.scan.exclude == ["tests"]
    assert config.scan.disable_default_excludes is True
    assert config.scan.follow_symlinks is True


def test_missing_file_raises() -> None:
    with pytest.raises(ConfigError):
        load_config_file(FIXTURES / "nonexistent.json")


def test_invalid_json_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config_file(bad)


def test_missing_fields_filled_with_defaults() -> None:
    config = load_config_file(FIXTURES / "config_minimal.json")
    assert config.default_profile is None
    assert config.execution.max_retries == 2
    assert config.execution.timeout_seconds == 600.0
    assert config.output.map_path == "PROJECT_MAP.md"
    assert config.output.overview_path == "PROJECT_OVERVIEW.md"
    assert config.output.generate_overview is True
    assert config.scan.include == []
    assert config.scan.exclude == []
    assert config.scan.disable_default_excludes is False
    assert config.scan.follow_symlinks is False
    assert config.analysis.max_file_description_words == 100


def test_unknown_fields_ignored() -> None:
    config = load_config_file(FIXTURES / "config_valid.json")
    assert isinstance(config, AppConfig)


def test_returns_appconfig() -> None:
    assert isinstance(load_config_file(FIXTURES / "config_valid.json"), AppConfig)
