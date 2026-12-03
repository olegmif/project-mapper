import pytest

from mapper.config import (
    AppConfig,
    ConfigError,
    GenerationSettings,
    ProfileSettings,
    build_default_config,
    merge_configs,
    select_profile,
)


def make_profile(base_url="http://127.0.0.1:8080/v1", model=None, extra_body=None, generation=None):
    return ProfileSettings(
        base_url=base_url,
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
        generation=generation or GenerationSettings(),
        extra_body=extra_body or {},
    )


def make_config(profiles=None, default_profile=None):
    cfg = build_default_config()
    return AppConfig(
        default_profile=default_profile,
        profiles=profiles or {},
        analysis=cfg.analysis,
        execution=cfg.execution,
        output=cfg.output,
        scan=cfg.scan,
    )


def test_cli_selects_profile_override_applies_only_to_target():
    defaults = make_config({"a": make_profile("url-a", "model-a"), "b": make_profile("url-b", "model-b")}, default_profile="a")
    profile_override = make_profile("url-override", "override-model")
    cfg = merge_configs(defaults, None, profile_override, {"default_profile": "b"})
    assert cfg.default_profile == "b"
    assert cfg.profiles["b"].model == "override-model"
    assert cfg.profiles["a"].model == "model-a"
    assert cfg.profiles["a"].base_url == "url-a"


def test_cli_model_beats_profile_override():
    defaults = make_config({"main": make_profile("url", "base-model")}, default_profile="main")
    profile_override = make_profile("url", "profile-model")
    cfg = merge_configs(defaults, None, profile_override, {"model": "cli-model"})
    assert cfg.profiles["main"].model == "cli-model"


def test_select_profile_returns_selected_profile():
    defaults = make_config({"a": make_profile("url-a", "model-a"), "b": make_profile("url-b", "model-b")}, default_profile="a")
    cfg = merge_configs(defaults, None, None, {"default_profile": "b"})
    assert select_profile(cfg, None).base_url == "url-b"


def test_unknown_cli_profile_name_raises():
    defaults = make_config({"a": make_profile("url-a"), "b": make_profile("url-b")}, default_profile="a")
    with pytest.raises(ConfigError):
        merge_configs(defaults, None, None, {"default_profile": "missing"})


def test_multiple_profiles_no_choice_with_override_raises():
    defaults = make_config({"a": make_profile("url-a"), "b": make_profile("url-b")})
    with pytest.raises(ConfigError):
        merge_configs(defaults, None, None, {"model": "test-model"})


def test_no_file_creates_default_profile_with_cli_model():
    cfg = merge_configs(build_default_config(), None, None, {"model": "test-model"})
    assert cfg.default_profile == "default"
    profile = cfg.profiles["default"]
    assert profile.model == "test-model"
    assert profile.base_url == "http://127.0.0.1:8080/v1"
    assert profile.max_file_tokens > 0
    assert profile.max_summary_tokens > 0
    assert profile.context_size > 0


def test_no_file_preserves_base_url_generation_context_size():
    cfg = merge_configs(
        build_default_config(),
        None,
        None,
        {"base_url": "https://example.com/v1", "generation": {"temperature": 0.9}, "context_size": 12345},
    )
    profile = cfg.profiles["default"]
    assert profile.base_url == "https://example.com/v1"
    assert profile.generation.temperature == 0.9
    assert profile.context_size == 12345


def test_new_named_profile_from_cli_inherits_defaults():
    defaults = make_config({"a": make_profile("url-a")}, default_profile="a")
    cfg = merge_configs(defaults, None, None, {"profiles": {"new": {"model": "new-model"}}})
    profile = cfg.profiles["new"]
    assert profile.model == "new-model"
    assert profile.base_url == "http://127.0.0.1:8080/v1"
    assert profile.context_size == 32768
    assert profile.max_file_tokens == 8192


def test_no_overrides_stays_empty():
    cfg = merge_configs(build_default_config(), None, None, {})
    assert cfg.profiles == {}
    assert cfg.default_profile is None


def test_inputs_not_mutated():
    defaults = make_config({"a": make_profile("url-a", "model-a"), "b": make_profile("url-b", "model-b")}, default_profile="a")
    profile_override = make_profile("url-override", "override-model")
    cli_profiles = {"new": {"model": "new-model"}}
    cli_overrides = {"default_profile": "b", "model": "cli-model", "profiles": cli_profiles}
    cfg = merge_configs(defaults, None, profile_override, cli_overrides)
    assert defaults.profiles["a"].model == "model-a"
    assert defaults.profiles["b"].model == "model-b"
    assert defaults.default_profile == "a"
    assert profile_override.model == "override-model"
    assert cli_overrides["profiles"] == {"new": {"model": "new-model"}}
    assert cfg.profiles["b"].model == "cli-model"


def test_file_config_profiles_merged_and_file_default_profile_used():
    defaults = make_config({"a": make_profile("url-a", "model-a")}, default_profile="a")
    file_config = make_config({"b": make_profile("url-b", "model-b")}, default_profile="b")
    cfg = merge_configs(defaults, file_config, None, {})
    assert set(cfg.profiles) == {"a", "b"}
    assert cfg.default_profile == "b"


def test_default_profile_from_merged_config_used_without_cli_name():
    defaults = make_config({"a": make_profile("url-a", "model-a"), "b": make_profile("url-b", "model-b")}, default_profile="a")
    profile_override = make_profile("url-override", "override-model")
    cfg = merge_configs(defaults, None, profile_override, {})
    assert cfg.default_profile == "a"
    assert cfg.profiles["a"].model == "override-model"
    assert cfg.profiles["b"].model == "model-b"


def test_sole_profile_auto_selected_without_default_profile():
    defaults = make_config({"only": make_profile("url-only", "model-only")})
    profile_override = make_profile("url-override", "override-model")
    cfg = merge_configs(defaults, None, profile_override, {})
    assert cfg.profiles["only"].model == "override-model"


def test_common_cli_beats_named_cli_profile_override():
    defaults = make_config({"a": make_profile("url-a", "base-model")}, default_profile="a")
    cfg = merge_configs(defaults, None, None, {"profiles": {"a": {"model": "named-model"}}, "model": "cli-model"})
    assert cfg.profiles["a"].model == "cli-model"


def test_profile_override_no_file_creates_default_profile():
    profile_override = make_profile("url-override", "override-model")
    cfg = merge_configs(build_default_config(), None, profile_override, {})
    assert cfg.default_profile == "default"
    assert cfg.profiles["default"].model == "override-model"
    assert cfg.profiles["default"].base_url == "url-override"


def test_explicit_unknown_name_without_profiles_raises():
    with pytest.raises(ConfigError):
        merge_configs(build_default_config(), None, None, {"default_profile": "missing", "model": "test-model"})


def test_error_message_lists_available_profiles():
    defaults = make_config({"a": make_profile("url-a"), "b": make_profile("url-b")})
    with pytest.raises(ConfigError) as excinfo:
        merge_configs(defaults, None, None, {"model": "test-model"})
    message = str(excinfo.value)
    assert "a" in message
    assert "b" in message


def test_cli_explicit_name_beats_file_default_profile():
    defaults = make_config({"a": make_profile("url-a", "model-a")}, default_profile="a")
    file_config = make_config({"b": make_profile("url-b", "model-b")}, default_profile="b")
    cfg = merge_configs(defaults, file_config, None, {"default_profile": "a", "model": "cli-model"})
    assert cfg.default_profile == "a"
    assert cfg.profiles["a"].model == "cli-model"
    assert cfg.profiles["b"].model == "model-b"


def test_cli_profiles_merged_with_file_profiles():
    defaults = make_config({"a": make_profile("url-a", "model-a")}, default_profile="a")
    file_config = make_config({"b": make_profile("url-b", "model-b")}, default_profile="b")
    cfg = merge_configs(defaults, file_config, None, {"profiles": {"c": {"model": "model-c"}}})
    assert set(cfg.profiles) == {"a", "b", "c"}
    assert cfg.profiles["c"].model == "model-c"
    assert cfg.profiles["c"].base_url == "http://127.0.0.1:8080/v1"
    assert cfg.default_profile == "b"


def test_profile_override_applies_to_file_selected_profile():
    defaults = make_config({"a": make_profile("url-a", "model-a")}, default_profile="a")
    file_config = make_config({"b": make_profile("url-b", "model-b")}, default_profile="b")
    profile_override = make_profile("url-override", "override-model")
    cfg = merge_configs(defaults, file_config, profile_override, {})
    assert cfg.default_profile == "b"
    assert cfg.profiles["b"].model == "override-model"
    assert cfg.profiles["b"].base_url == "url-override"
    assert cfg.profiles["a"].model == "model-a"


def test_named_cli_profile_override_leaves_other_profiles_unchanged():
    defaults = make_config({"a": make_profile("url-a", "model-a"), "b": make_profile("url-b", "model-b")}, default_profile="a")
    cfg = merge_configs(defaults, None, None, {"profiles": {"new": {"model": "new-model"}}})
    assert cfg.profiles["a"].model == "model-a"
    assert cfg.profiles["b"].model == "model-b"
    assert cfg.profiles["new"].model == "new-model"
