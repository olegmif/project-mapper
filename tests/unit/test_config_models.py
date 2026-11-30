from dataclasses import FrozenInstanceError

import pytest

from mapper.config import (
    AppConfig,
    AnalysisSettings,
    ExecutionSettings,
    GenerationSettings,
    OutputSettings,
    ProfileSettings,
    ScanSettings,
)


def test_generation_settings_defaults() -> None:
    g = GenerationSettings()
    assert g.temperature == 0.1
    assert g.top_p is None
    assert g.max_tokens == 1024
    assert g.seed is None
    assert g.stop == []
    assert g.stream is False
    assert g.extra_body == {}


def test_generation_settings_explicit_values() -> None:
    g = GenerationSettings(
        temperature=0.5,
        top_p=0.9,
        max_tokens=512,
        seed=42,
        stop=["END"],
        stream=True,
        extra_body={"foo": "bar"},
    )
    assert g.temperature == 0.5
    assert g.top_p == 0.9
    assert g.max_tokens == 512
    assert g.seed == 42
    assert g.stop == ["END"]
    assert g.stream is True
    assert g.extra_body == {"foo": "bar"}


def test_generation_settings_immutable() -> None:
    g = GenerationSettings()
    with pytest.raises(FrozenInstanceError):
        g.temperature = 0.5


def test_profile_settings_with_required_fields() -> None:
    p = ProfileSettings(
        base_url="http://localhost:8080",
        model="model-1",
        api_key_env="API_KEY",
        headers={"Authorization": "Bearer token"},
        context_size=4096,
        system_prompt_reserve=512,
        chat_template_reserve=1024,
        output_token_reserve=256,
        max_file_tokens=2048,
        max_summary_tokens=1024,
        connect_timeout_seconds=5.0,
        read_timeout_seconds=30.0,
        generation=GenerationSettings(),
        extra_body={"key": "value"},
    )
    assert p.base_url == "http://localhost:8080"
    assert p.model == "model-1"
    assert p.api_key_env == "API_KEY"
    assert p.headers == {"Authorization": "Bearer token"}
    assert p.context_size == 4096
    assert p.system_prompt_reserve == 512
    assert p.chat_template_reserve == 1024
    assert p.output_token_reserve == 256
    assert p.max_file_tokens == 2048
    assert p.max_summary_tokens == 1024
    assert p.connect_timeout_seconds == 5.0
    assert p.read_timeout_seconds == 30.0
    assert p.generation == GenerationSettings()
    assert p.extra_body == {"key": "value"}


def test_app_config_with_multiple_profiles() -> None:
    profile_a = ProfileSettings(
        base_url="http://a",
        model="m1",
        api_key_env="A_KEY",
        headers={},
        context_size=4096,
        system_prompt_reserve=512,
        chat_template_reserve=1024,
        output_token_reserve=256,
        max_file_tokens=2048,
        max_summary_tokens=1024,
        connect_timeout_seconds=5.0,
        read_timeout_seconds=30.0,
        generation=GenerationSettings(),
        extra_body={},
    )
    profile_b = ProfileSettings(
        base_url="http://b",
        model="m2",
        api_key_env="B_KEY",
        headers={"X": "y"},
        context_size=8192,
        system_prompt_reserve=1024,
        chat_template_reserve=2048,
        output_token_reserve=512,
        max_file_tokens=4096,
        max_summary_tokens=2048,
        connect_timeout_seconds=10.0,
        read_timeout_seconds=60.0,
        generation=GenerationSettings(temperature=0.3),
        extra_body={"x": "1"},
    )
    cfg = AppConfig(
        default_profile="a",
        profiles={"a": profile_a, "b": profile_b},
        analysis=AnalysisSettings(
            max_file_description_words=100,
            max_directory_description_words=200,
            max_project_description_words=400,
        ),
        execution=ExecutionSettings(
            max_retries=3,
            timeout_seconds=60.0,
            connect_timeout_seconds=5.0,
            report_every=10,
            parallel_requests=2,
        ),
        output=OutputSettings(
            map_path="map.md",
            overview_path="overview.md",
            generate_overview=True,
        ),
        scan=ScanSettings(),
    )
    assert cfg.default_profile == "a"
    assert cfg.profiles == {"a": profile_a, "b": profile_b}


def test_scan_settings_defaults() -> None:
    s = ScanSettings()
    assert s.include == []
    assert s.exclude == []
    assert s.disable_default_excludes is False
    assert s.follow_symlinks is False


def test_extra_body_not_shared_between_instances() -> None:
    g1 = GenerationSettings()
    g2 = GenerationSettings()
    assert g1.extra_body is not g2.extra_body


def test_stop_not_shared_between_instances() -> None:
    g1 = GenerationSettings()
    g2 = GenerationSettings()
    assert g1.stop is not g2.stop
