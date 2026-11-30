from mapper.config import (
    AppConfig,
    GenerationSettings,
    ProfileSettings,
    build_default_config,
    merge_configs,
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


def test_defaults_only():
    cfg = merge_configs(build_default_config(), None, None, {})
    assert isinstance(cfg, AppConfig)
    assert cfg.default_profile is None
    assert cfg.profiles == {}
    assert cfg.output.map_path == "PROJECT_MAP.md"


def test_file_overrides_defaults():
    defaults = build_default_config()
    file_config = make_config({"main": make_profile("https://example.com/v1", "m1")}, default_profile="main")
    cfg = merge_configs(defaults, file_config, None, {})
    assert cfg.default_profile == "main"
    assert cfg.profiles["main"].base_url == "https://example.com/v1"
    assert cfg.profiles["main"].model == "m1"


def test_profile_overrides_file():
    defaults = build_default_config()
    file_config = make_config({"main": make_profile("https://example.com/v1", "file-model")}, default_profile="main")
    profile_override = make_profile("https://example.com/v1", "profile-model")
    cfg = merge_configs(defaults, file_config, profile_override, {})
    assert cfg.profiles["main"].model == "profile-model"


def test_cli_overrides_profile():
    defaults = build_default_config()
    file_config = make_config({"main": make_profile("https://example.com/v1", "file-model")}, default_profile="main")
    profile_override = make_profile("https://example.com/v1", "profile-model")
    cfg = merge_configs(defaults, file_config, profile_override, {"model": "cli-model"})
    assert cfg.profiles["main"].model == "cli-model"


def test_partial_generation_override():
    defaults = make_config({"main": make_profile()}, default_profile="main")
    cfg = merge_configs(defaults, None, None, {"generation": {"temperature": 0.7}})
    assert cfg.profiles["main"].generation.temperature == 0.7
    assert cfg.profiles["main"].generation.max_tokens == 1024


def test_partial_extra_body_override():
    defaults = make_config({"main": make_profile(extra_body={"a": 1})}, default_profile="main")
    cfg = merge_configs(defaults, None, None, {"extra_body": {"b": 2}})
    assert cfg.profiles["main"].extra_body == {"a": 1, "b": 2}


def test_profiles_merge_by_keys():
    defaults = make_config({"a": make_profile("url-a", "model-a")})
    file_config = make_config({"a": make_profile("url-a-new"), "b": make_profile("url-b")})
    cfg = merge_configs(defaults, file_config, None, {})
    assert cfg.profiles["a"].base_url == "url-a-new"
    assert cfg.profiles["a"].model == "model-a"
    assert cfg.profiles["b"].base_url == "url-b"


def test_none_in_cli_does_not_override():
    defaults = make_config({"main": make_profile("https://example.com/v1", "base-model")}, default_profile="main")
    cfg = merge_configs(defaults, None, None, {"model": None})
    assert cfg.profiles["main"].model == "base-model"


def test_inputs_not_mutated():
    defaults = build_default_config()
    file_config = make_config({"main": make_profile("url", "file-model")}, default_profile="main")
    profile_override = make_profile("url", "profile-model")
    cfg = merge_configs(defaults, file_config, profile_override, {"model": "cli-model"})
    assert file_config.profiles["main"].model == "file-model"
    assert profile_override.model == "profile-model"
    assert defaults.profiles == {}
    assert cfg.profiles["main"].model == "cli-model"


def test_returns_app_config():
    cfg = merge_configs(build_default_config(), None, None, {})
    assert isinstance(cfg, AppConfig)
