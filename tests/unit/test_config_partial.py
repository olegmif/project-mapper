from copy import deepcopy
from pathlib import Path
import json

import pytest

from mapper.config import (
    AppConfig,
    GenerationSettings,
    ProfileSettings,
    RESET,
    build_default_config,
    load_config_file,
    merge_configs,
)


def _profile(temperature=0.8, max_tokens=1024, model=None):
    return ProfileSettings(
        base_url="http://example.com/v1",
        model=model,
        api_key_env=None,
        headers={},
        context_size=32768,
        system_prompt_reserve=1024,
        chat_template_reserve=512,
        output_token_reserve=4096,
        max_file_tokens=8192,
        max_summary_tokens=8192,
        connect_timeout_seconds=10.0,
        read_timeout_seconds=600.0,
        generation=GenerationSettings(temperature=temperature, max_tokens=max_tokens),
        extra_body={},
    )


def _config(profiles=None, default_profile=None):
    cfg = build_default_config()
    return AppConfig(
        default_profile=default_profile,
        profiles=profiles or {},
        analysis=cfg.analysis,
        execution=cfg.execution,
        output=cfg.output,
        scan=cfg.scan,
    )


def _write_json(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_load_single_generation_field_merges(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"generation": {"max_tokens": 4096}}}})
    file_config = load_config_file(path)
    assert "max_tokens" in file_config.profiles["main"].generation.explicit_fields
    assert "temperature" not in file_config.profiles["main"].generation.explicit_fields
    defaults = _config({"main": _profile(temperature=0.8, max_tokens=1024)}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].generation.temperature == 0.8
    assert merged.profiles["main"].generation.max_tokens == 4096


def test_explicit_temperature_overrides_default(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"generation": {"temperature": 0.1}}}})
    file_config = load_config_file(path)
    defaults = _config({"main": _profile(temperature=0.8)}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].generation.temperature == 0.1


def test_missing_sections_preserve_base_values(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"base_url": "http://other.com/v1"}}})
    file_config = load_config_file(path)
    defaults = _config({"main": _profile()}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].base_url == "http://other.com/v1"
    assert merged.profiles["main"].model is None
    assert merged.analysis.max_file_description_words == defaults.analysis.max_file_description_words
    assert merged.analysis.max_directory_description_words == defaults.analysis.max_directory_description_words
    assert merged.analysis.max_project_description_words == defaults.analysis.max_project_description_words
    assert merged.execution.max_retries == defaults.execution.max_retries
    assert merged.execution.timeout_seconds == defaults.execution.timeout_seconds
    assert merged.output.map_path == defaults.output.map_path
    assert merged.output.generate_overview == defaults.output.generate_overview
    assert merged.scan.include == defaults.scan.include
    assert merged.scan.exclude == defaults.scan.exclude
    assert merged.scan.follow_symlinks == defaults.scan.follow_symlinks


def test_stage_overrides_single_field_not_explicit(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"analysis": {"stage_overrides": {"summarize": {"max_tokens": 4096}}}})
    file_config = load_config_file(path)
    stage = file_config.analysis.stage_overrides["summarize"]
    assert "max_tokens" in stage.explicit_fields
    assert "temperature" not in stage.explicit_fields
    defaults = _config()
    merged = merge_configs(defaults, file_config, None, {})
    stage_merged = merged.analysis.stage_overrides["summarize"]
    assert stage_merged.max_tokens == 4096
    assert stage_merged.temperature == 0.1


def test_programmatic_generation_partial_override() -> None:
    defaults = _config({"main": _profile(temperature=0.8, max_tokens=1024)}, default_profile="main")
    merged = merge_configs(defaults, None, None, {"generation": GenerationSettings(max_tokens=4096)})
    assert merged.profiles["main"].generation.temperature == 0.8
    assert merged.profiles["main"].generation.max_tokens == 4096
    merged_explicit = merge_configs(
        defaults, None, None, {"generation": GenerationSettings(temperature=0.5, max_tokens=4096)}
    )
    assert merged_explicit.profiles["main"].generation.temperature == 0.5
    assert merged_explicit.profiles["main"].generation.max_tokens == 4096


def test_explicit_falsy_values_applied(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {
            "output": {"generate_overview": False},
            "execution": {"max_retries": 0},
            "scan": {"include": []},
        },
    )
    file_config = load_config_file(path)
    defaults = _config()
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.output.generate_overview is False
    assert merged.execution.max_retries == 0
    assert merged.scan.include == []


def test_none_does_not_override_and_reset_resets_nullable(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"model": None}}})
    file_config = load_config_file(path)
    defaults = _config({"main": _profile(model="base-model")}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].model == "base-model"
    merged_reset = merge_configs(defaults, None, None, {"model": RESET})
    assert merged_reset.profiles["main"].model is None


def test_copy_and_remerge_preserve_metadata(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"generation": {"max_tokens": 4096}}}})
    file_config = load_config_file(path)
    copied = deepcopy(file_config)
    assert "profiles" in copied.explicit_fields
    assert "max_tokens" in copied.profiles["main"].generation.explicit_fields
    defaults = _config({"main": _profile(temperature=0.8, max_tokens=1024)}, default_profile="main")
    merged = merge_configs(defaults, copied, None, {})
    merged_again = merge_configs(merged, copied, None, {})
    assert merged_again.profiles["main"].generation.max_tokens == 4096
    assert merged_again.profiles["main"].generation.temperature == 0.8


def test_unknown_fields_ignored(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {"unknown_key": {"foo": "bar"}, "profiles": {"main": {"base_url": "http://x/v1"}}},
    )
    file_config = load_config_file(path)
    assert "unknown_key" not in file_config.explicit_fields
    defaults = _config({"main": _profile()}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].base_url == "http://x/v1"


def test_inputs_not_mutated(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"generation": {"max_tokens": 4096}}}})
    file_config = load_config_file(path)
    defaults = _config({"main": _profile(temperature=0.8, max_tokens=1024)}, default_profile="main")
    profile_override = _profile(temperature=0.5)
    cli_overrides = {"generation": {"temperature": 0.9}}
    merge_configs(defaults, file_config, profile_override, cli_overrides)
    assert file_config.profiles["main"].generation.max_tokens == 4096
    assert defaults.profiles["main"].generation.temperature == 0.8
    assert profile_override.generation.temperature == 0.5
    assert cli_overrides == {"generation": {"temperature": 0.9}}
