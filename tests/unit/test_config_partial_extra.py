from copy import deepcopy
from pathlib import Path
import json

from mapper.config import (
    AppConfig,
    GenerationSettings,
    ProfileSettings,
    RESET,
    build_default_config,
    load_config_file,
    merge_configs,
)


def _profile(temperature=0.8, max_tokens=1024, model=None, headers=None, extra_body=None):
    return ProfileSettings(
        base_url="http://example.com/v1",
        model=model,
        api_key_env=None,
        headers=headers or {},
        context_size=32768,
        system_prompt_reserve=1024,
        chat_template_reserve=512,
        output_token_reserve=4096,
        max_file_tokens=8192,
        max_summary_tokens=8192,
        connect_timeout_seconds=10.0,
        read_timeout_seconds=600.0,
        generation=GenerationSettings(temperature=temperature, max_tokens=max_tokens),
        extra_body=extra_body or {},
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


def test_profile_explicit_fields_only_given_keys(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"base_url": "http://x/v1", "headers": {"a": "1"}}}})
    file_config = load_config_file(path)
    profile = file_config.profiles["main"]
    assert "base_url" in profile.explicit_fields
    assert "headers" in profile.explicit_fields
    assert "model" not in profile.explicit_fields
    assert "generation" not in profile.explicit_fields
    assert "extra_body" not in profile.explicit_fields


def test_execution_output_scan_explicit_fields(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {
            "execution": {"max_retries": 3},
            "output": {"map_path": "MAP.md"},
            "scan": {"follow_symlinks": True},
        },
    )
    file_config = load_config_file(path)
    assert "max_retries" in file_config.execution.explicit_fields
    assert "timeout_seconds" not in file_config.execution.explicit_fields
    assert "map_path" in file_config.output.explicit_fields
    assert "overview_path" not in file_config.output.explicit_fields
    assert "follow_symlinks" in file_config.scan.explicit_fields
    assert "include" not in file_config.scan.explicit_fields


def test_stage_overrides_merge_preserves_other_fields(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {"analysis": {"stage_overrides": {"summarize": {"max_tokens": 4096}}}},
    )
    file_config = load_config_file(path)
    defaults = _config()
    defaults = AppConfig(
        default_profile=None,
        profiles={},
        analysis=defaults.analysis.__class__(
            max_file_description_words=100,
            max_directory_description_words=200,
            max_project_description_words=500,
            stage_overrides={"summarize": GenerationSettings(temperature=0.5, max_tokens=1024)},
        ),
        execution=defaults.execution,
        output=defaults.output,
        scan=defaults.scan,
    )
    merged = merge_configs(defaults, file_config, None, {})
    stage = merged.analysis.stage_overrides["summarize"]
    assert stage.max_tokens == 4096
    assert stage.temperature == 0.5


def test_dict_merge_by_keys_headers(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {"profiles": {"main": {"headers": {"a": "1"}}}},
    )
    file_config = load_config_file(path)
    defaults = _config({"main": _profile(headers={"b": "2"})}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].headers == {"b": "2", "a": "1"}


def test_explicit_default_value_still_applied(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {"profiles": {"main": {"generation": {"max_tokens": 1024}}}},
    )
    file_config = load_config_file(path)
    assert "max_tokens" in file_config.profiles["main"].generation.explicit_fields
    defaults = _config({"main": _profile(temperature=0.8, max_tokens=1024)}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].generation.max_tokens == 1024
    assert merged.profiles["main"].generation.temperature == 0.8


def test_reset_nullable_api_key_env(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"api_key_env": None}}})
    file_config = load_config_file(path)
    defaults = _config({"main": _profile()}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].api_key_env is None
    merged_reset = merge_configs(defaults, None, None, {"api_key_env": RESET})
    assert merged_reset.profiles["main"].api_key_env is None


def test_unknown_nested_profile_field_ignored(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {"profiles": {"main": {"base_url": "http://x/v1", "unknown_nested": "foo"}}},
    )
    file_config = load_config_file(path)
    assert "unknown_nested" not in file_config.profiles["main"].explicit_fields
    defaults = _config({"main": _profile()}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.profiles["main"].base_url == "http://x/v1"


def test_explicit_default_profile_applied(tmp_path: Path) -> None:
    path = _write_json(
        tmp_path,
        {"default_profile": "main", "profiles": {"main": {"base_url": "http://x/v1"}}},
    )
    file_config = load_config_file(path)
    assert "default_profile" in file_config.explicit_fields
    defaults = _config({"main": _profile()}, default_profile="main")
    merged = merge_configs(defaults, file_config, None, {})
    assert merged.default_profile == "main"


def test_explicit_metadata_survives_merge_and_copy(tmp_path: Path) -> None:
    path = _write_json(tmp_path, {"profiles": {"main": {"generation": {"max_tokens": 4096}}}})
    file_config = load_config_file(path)
    copied = deepcopy(file_config)
    defaults = _config({"main": _profile(temperature=0.8, max_tokens=1024)}, default_profile="main")
    merged = merge_configs(defaults, copied, None, {})
    assert "max_tokens" in copied.profiles["main"].generation.explicit_fields
    assert merged.profiles["main"].generation.max_tokens == 4096
