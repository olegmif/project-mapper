import pytest

from mapper.config import AppConfig, ProfileSettings, GenerationSettings, ConfigError, select_profile


def make_profile(base_url: str = "http://127.0.0.1:8080/v1", model: str | None = None) -> ProfileSettings:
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
        generation=GenerationSettings(),
        extra_body={},
    )


def make_config(profiles: dict[str, ProfileSettings], default_profile: str | None = None) -> AppConfig:
    from mapper.config import (
        AnalysisSettings, ExecutionSettings, OutputSettings, ScanSettings,
    )
    return AppConfig(
        default_profile=default_profile,
        profiles=profiles,
        analysis=AnalysisSettings(100, 200, 500, {}),
        execution=ExecutionSettings(2, 600.0, 10.0, 1, 1),
        output=OutputSettings("PROJECT_MAP.md", "PROJECT_OVERVIEW.md", True),
        scan=ScanSettings([], [], False, False),
    )


def test_select_explicit_profile():
    cfg = make_config({"a": make_profile("a"), "b": make_profile("b")})
    assert select_profile(cfg, "a").base_url == "a"


def test_select_default_profile():
    cfg = make_config({"a": make_profile("a"), "b": make_profile("b")}, default_profile="b")
    assert select_profile(cfg, None).base_url == "b"


def test_select_single_profile():
    cfg = make_config({"only": make_profile("only")})
    assert select_profile(cfg, None).base_url == "only"


def test_multiple_profiles_no_choice_raises():
    cfg = make_config({"a": make_profile("a"), "b": make_profile("b")})
    with pytest.raises(ConfigError):
        select_profile(cfg, None)


def test_missing_profile_raises():
    cfg = make_config({"a": make_profile("a")})
    with pytest.raises(ConfigError):
        select_profile(cfg, "missing")


def test_empty_profiles_raises():
    cfg = make_config({})
    with pytest.raises(ConfigError):
        select_profile(cfg, None)


def test_returns_profile_settings():
    cfg = make_config({"a": make_profile("a")})
    assert isinstance(select_profile(cfg, "a"), ProfileSettings)
