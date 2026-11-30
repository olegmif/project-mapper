from mapper.config import DEFAULT_PROFILE, AppConfig, build_default_config


def test_returns_appconfig() -> None:
    config = build_default_config()
    assert isinstance(config, AppConfig)


def test_default_profile_values() -> None:
    assert DEFAULT_PROFILE.base_url == "http://127.0.0.1:8080/v1"
    assert DEFAULT_PROFILE.model is None
    assert DEFAULT_PROFILE.context_size == 32768
    assert DEFAULT_PROFILE.system_prompt_reserve == 1024
    assert DEFAULT_PROFILE.chat_template_reserve == 512
    assert DEFAULT_PROFILE.output_token_reserve == 4096
    assert DEFAULT_PROFILE.max_file_tokens == 8192
    assert DEFAULT_PROFILE.max_summary_tokens == 8192
    assert DEFAULT_PROFILE.generation.temperature == 0.1
    assert DEFAULT_PROFILE.generation.max_tokens == 1024
    assert DEFAULT_PROFILE.generation.stream is False
    assert DEFAULT_PROFILE.generation.extra_body == {}


def test_execution_output_scan_values() -> None:
    config = build_default_config()
    assert config.execution.max_retries == 2
    assert config.execution.timeout_seconds == 600.0
    assert config.execution.connect_timeout_seconds == 10.0
    assert config.execution.report_every == 1
    assert config.execution.parallel_requests == 1
    assert config.output.map_path == "PROJECT_MAP.md"
    assert config.output.overview_path == "PROJECT_OVERVIEW.md"
    assert config.output.generate_overview is True
    assert config.scan.include == []
    assert config.scan.exclude == []
    assert config.scan.disable_default_excludes is False
    assert config.scan.follow_symlinks is False


def test_default_profile_and_profiles_empty() -> None:
    config = build_default_config()
    assert config.default_profile is None
    assert config.profiles == {}


def test_repeated_calls_independent() -> None:
    a = build_default_config()
    b = build_default_config()
    assert a.execution is not b.execution
    assert a.output is not b.output
    assert a.scan is not b.scan
    assert a.scan.include is not b.scan.include
    assert a.scan.exclude is not b.scan.exclude
    assert a.analysis is not b.analysis
