from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class GenerationSettings:
    temperature: float = 0.1
    top_p: float | None = None
    max_tokens: int = 1024
    seed: int | None = None
    stop: list[str] = field(default_factory=list)
    stream: bool = False
    extra_body: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ProfileSettings:
    base_url: str
    model: str | None
    api_key_env: str | None
    headers: dict[str, str]
    context_size: int
    system_prompt_reserve: int
    chat_template_reserve: int
    output_token_reserve: int
    max_file_tokens: int
    max_summary_tokens: int
    connect_timeout_seconds: float
    read_timeout_seconds: float
    generation: GenerationSettings
    extra_body: dict[str, Any]


@dataclass(frozen=True)
class AnalysisSettings:
    max_file_description_words: int
    max_directory_description_words: int
    max_project_description_words: int
    stage_overrides: dict[str, GenerationSettings] = field(default_factory=dict)


@dataclass(frozen=True)
class ExecutionSettings:
    max_retries: int
    timeout_seconds: float
    connect_timeout_seconds: float
    report_every: int
    parallel_requests: int


@dataclass(frozen=True)
class OutputSettings:
    map_path: str
    overview_path: str
    generate_overview: bool


@dataclass(frozen=True)
class ScanSettings:
    include: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    disable_default_excludes: bool = False
    follow_symlinks: bool = False


@dataclass(frozen=True)
class AppConfig:
    default_profile: str | None
    profiles: dict[str, ProfileSettings]
    analysis: AnalysisSettings
    execution: ExecutionSettings
    output: OutputSettings
    scan: ScanSettings

DEFAULT_PROFILE = ProfileSettings(
    base_url="http://127.0.0.1:8080/v1",
    model=None,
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
    generation=GenerationSettings(temperature=0.1, max_tokens=1024, stream=False),
    extra_body={},
)


def build_default_config() -> AppConfig:
    return AppConfig(
        default_profile=None,
        profiles={},
        analysis=AnalysisSettings(
            max_file_description_words=100,
            max_directory_description_words=200,
            max_project_description_words=500,
            stage_overrides={},
        ),
        execution=ExecutionSettings(
            max_retries=2,
            timeout_seconds=600.0,
            connect_timeout_seconds=10.0,
            report_every=1,
            parallel_requests=1,
        ),
        output=OutputSettings(
            map_path="PROJECT_MAP.md",
            overview_path="PROJECT_OVERVIEW.md",
            generate_overview=True,
        ),
        scan=ScanSettings(
            include=[],
            exclude=[],
            disable_default_excludes=False,
            follow_symlinks=False,
        ),
    )


import json
from pathlib import Path


class ConfigError(Exception):
    """Raised when a config file cannot be loaded or parsed."""


def _generation_from_dict(data: dict[str, Any], default: GenerationSettings) -> GenerationSettings:
    return GenerationSettings(
        temperature=data.get("temperature", default.temperature),
        top_p=data.get("top_p", default.top_p),
        max_tokens=data.get("max_tokens", default.max_tokens),
        seed=data.get("seed", default.seed),
        stop=data.get("stop", list(default.stop)),
        stream=data.get("stream", default.stream),
        extra_body=dict(data.get("extra_body", default.extra_body)),
    )


def _profile_from_dict(name: str, data: dict[str, Any], default: ProfileSettings) -> ProfileSettings:
    generation = _generation_from_dict(data.get("generation", {}), default.generation)
    return ProfileSettings(
        base_url=data.get("base_url", default.base_url),
        model=data.get("model", default.model),
        api_key_env=data.get("api_key_env", default.api_key_env),
        headers=dict(data.get("headers", default.headers)),
        context_size=data.get("context_size", default.context_size),
        system_prompt_reserve=data.get("system_prompt_reserve", default.system_prompt_reserve),
        chat_template_reserve=data.get("chat_template_reserve", default.chat_template_reserve),
        output_token_reserve=data.get("output_token_reserve", default.output_token_reserve),
        max_file_tokens=data.get("max_file_tokens", default.max_file_tokens),
        max_summary_tokens=data.get("max_summary_tokens", default.max_summary_tokens),
        connect_timeout_seconds=data.get("connect_timeout_seconds", default.connect_timeout_seconds),
        read_timeout_seconds=data.get("read_timeout_seconds", default.read_timeout_seconds),
        generation=generation,
        extra_body=dict(data.get("extra_body", default.extra_body)),
    )


def load_config_file(path: Path) -> AppConfig:
    if not path.exists():
        raise ConfigError(f"Config file not found: {path}")
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"Cannot read config file {path}: {exc}") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in config file {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"Config file {path} must contain a JSON object")

    default = build_default_config()

    profiles: dict[str, ProfileSettings] = {}
    raw_profiles = data.get("profiles", {})
    if isinstance(raw_profiles, dict):
        for name, raw_profile in raw_profiles.items():
            if isinstance(raw_profile, dict):
                profiles[name] = _profile_from_dict(name, raw_profile, DEFAULT_PROFILE)

    raw_analysis = data.get("analysis", {})
    if isinstance(raw_analysis, dict):
        raw_overrides = raw_analysis.get("stage_overrides", {})
        stage_overrides = {}
        if isinstance(raw_overrides, dict):
            for name, raw_gen in raw_overrides.items():
                if isinstance(raw_gen, dict):
                    stage_overrides[name] = _generation_from_dict(raw_gen, GenerationSettings())
        analysis = AnalysisSettings(
            max_file_description_words=raw_analysis.get("max_file_description_words", default.analysis.max_file_description_words),
            max_directory_description_words=raw_analysis.get("max_directory_description_words", default.analysis.max_directory_description_words),
            max_project_description_words=raw_analysis.get("max_project_description_words", default.analysis.max_project_description_words),
            stage_overrides=stage_overrides,
        )
    else:
        analysis = default.analysis

    raw_execution = data.get("execution", {})
    if isinstance(raw_execution, dict):
        execution = ExecutionSettings(
            max_retries=raw_execution.get("max_retries", default.execution.max_retries),
            timeout_seconds=raw_execution.get("timeout_seconds", default.execution.timeout_seconds),
            connect_timeout_seconds=raw_execution.get("connect_timeout_seconds", default.execution.connect_timeout_seconds),
            report_every=raw_execution.get("report_every", default.execution.report_every),
            parallel_requests=raw_execution.get("parallel_requests", default.execution.parallel_requests),
        )
    else:
        execution = default.execution

    raw_output = data.get("output", {})
    if isinstance(raw_output, dict):
        output = OutputSettings(
            map_path=raw_output.get("map_path", default.output.map_path),
            overview_path=raw_output.get("overview_path", default.output.overview_path),
            generate_overview=raw_output.get("generate_overview", default.output.generate_overview),
        )
    else:
        output = default.output

    raw_scan = data.get("scan", {})
    if isinstance(raw_scan, dict):
        scan = ScanSettings(
            include=list(raw_scan.get("include", default.scan.include)),
            exclude=list(raw_scan.get("exclude", default.scan.exclude)),
            disable_default_excludes=raw_scan.get("disable_default_excludes", default.scan.disable_default_excludes),
            follow_symlinks=raw_scan.get("follow_symlinks", default.scan.follow_symlinks),
        )
    else:
        scan = default.scan

    default_profile = data.get("default_profile", default.default_profile)

    return AppConfig(
        default_profile=default_profile,
        profiles=profiles,
        analysis=analysis,
        execution=execution,
        output=output,
        scan=scan,
    )


def select_profile(config: AppConfig, profile_name: str | None) -> ProfileSettings:
    if profile_name is not None:
        if profile_name in config.profiles:
            return config.profiles[profile_name]
        available = list(config.profiles)
        raise ConfigError(f"Profile '{profile_name}' not found. Available profiles: {available}")
    if config.default_profile is not None:
        if config.default_profile in config.profiles:
            return config.profiles[config.default_profile]
        available = list(config.profiles)
        raise ConfigError(f"Default profile '{config.default_profile}' not found. Available profiles: {available}")
    if len(config.profiles) == 1:
        return next(iter(config.profiles.values()))
    available = list(config.profiles)
    if not available:
        raise ConfigError("No profiles available")
    raise ConfigError(f"Multiple profiles available and no choice specified. Available profiles: {available}")
