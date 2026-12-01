import inspect
from dataclasses import dataclass, field
from typing import Any


class _TrackedConfig:
    @property
    def explicit_fields(self) -> frozenset[str]:
        return self._explicit_fields


def _track_explicit(cls: type) -> type:
    original_init = cls.__init__
    params = [p for p in inspect.signature(cls).parameters.values() if p.name != "self"]

    def __init__(self, *args, **kwargs):
        explicit: list[str] = []
        for index, _value in enumerate(args):
            if index < len(params):
                explicit.append(params[index].name)
        explicit.extend(kwargs)
        original_init(self, *args, **kwargs)
        object.__setattr__(self, "_explicit_fields", frozenset(explicit))

    cls.__init__ = __init__
    return cls


def _set_explicit_fields(obj: _TrackedConfig, explicit: frozenset[str]) -> None:
    object.__setattr__(obj, "_explicit_fields", explicit)


def _present_fields(data: dict[str, Any], names: tuple[str, ...]) -> frozenset[str]:
    return frozenset(name for name in names if name in data)


@_track_explicit
@dataclass(frozen=True)
class GenerationSettings(_TrackedConfig):
    temperature: float = 0.1
    top_p: float | None = None
    max_tokens: int = 1024
    seed: int | None = None
    stop: list[str] = field(default_factory=list)
    stream: bool = False
    extra_body: dict[str, Any] = field(default_factory=dict)


@_track_explicit
@dataclass(frozen=True)
class ProfileSettings(_TrackedConfig):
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


@_track_explicit
@dataclass(frozen=True)
class AnalysisSettings(_TrackedConfig):
    max_file_description_words: int
    max_directory_description_words: int
    max_project_description_words: int
    stage_overrides: dict[str, GenerationSettings] = field(default_factory=dict)


@_track_explicit
@dataclass(frozen=True)
class ExecutionSettings(_TrackedConfig):
    max_retries: int
    timeout_seconds: float
    connect_timeout_seconds: float
    report_every: int
    parallel_requests: int


@_track_explicit
@dataclass(frozen=True)
class OutputSettings(_TrackedConfig):
    map_path: str
    overview_path: str
    generate_overview: bool


@_track_explicit
@dataclass(frozen=True)
class ScanSettings(_TrackedConfig):
    include: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    disable_default_excludes: bool = False
    follow_symlinks: bool = False


@_track_explicit
@dataclass(frozen=True)
class AppConfig(_TrackedConfig):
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
    kwargs: dict[str, Any] = {
        "temperature": data.get("temperature", default.temperature),
        "top_p": data.get("top_p", default.top_p),
        "max_tokens": data.get("max_tokens", default.max_tokens),
        "seed": data.get("seed", default.seed),
        "stop": list(data["stop"]) if "stop" in data else list(default.stop),
        "stream": data.get("stream", default.stream),
        "extra_body": dict(data["extra_body"]) if "extra_body" in data else dict(default.extra_body),
    }
    obj = GenerationSettings(**kwargs)
    _set_explicit_fields(obj, frozenset(key for key in kwargs if key in data))
    return obj


def _profile_from_dict(name: str, data: dict[str, Any], default: ProfileSettings) -> ProfileSettings:
    generation = _generation_from_dict(data.get("generation", {}), default.generation)
    obj = ProfileSettings(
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
    _set_explicit_fields(obj, _present_fields(data, (
        "base_url", "model", "api_key_env", "headers", "context_size",
        "system_prompt_reserve", "chat_template_reserve", "output_token_reserve",
        "max_file_tokens", "max_summary_tokens", "connect_timeout_seconds",
        "read_timeout_seconds", "generation", "extra_body",
    )))
    return obj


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
        _set_explicit_fields(analysis, _present_fields(raw_analysis, (
            "max_file_description_words", "max_directory_description_words",
            "max_project_description_words", "stage_overrides",
        )))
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
        _set_explicit_fields(execution, _present_fields(raw_execution, (
            "max_retries", "timeout_seconds", "connect_timeout_seconds",
            "report_every", "parallel_requests",
        )))
    else:
        execution = default.execution

    raw_output = data.get("output", {})
    if isinstance(raw_output, dict):
        output = OutputSettings(
            map_path=raw_output.get("map_path", default.output.map_path),
            overview_path=raw_output.get("overview_path", default.output.overview_path),
            generate_overview=raw_output.get("generate_overview", default.output.generate_overview),
        )
        _set_explicit_fields(output, _present_fields(raw_output, (
            "map_path", "overview_path", "generate_overview",
        )))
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
        _set_explicit_fields(scan, _present_fields(raw_scan, (
            "include", "exclude", "disable_default_excludes", "follow_symlinks",
        )))
    else:
        scan = default.scan

    default_profile = data.get("default_profile", default.default_profile)

    app = AppConfig(
        default_profile=default_profile,
        profiles=profiles,
        analysis=analysis,
        execution=execution,
        output=output,
        scan=scan,
    )
    _set_explicit_fields(app, _present_fields(data, (
        "default_profile", "profiles", "analysis", "execution", "output", "scan",
    )))
    return app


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

import copy

# Sentinel used to explicitly reset a field to None (e.g. model).
RESET = object()


def _merge_dict(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if value is None:
            continue
        merged[key] = value
    return merged


def _merge_generation(
    base: GenerationSettings,
    override: dict[str, Any] | GenerationSettings | None,
) -> GenerationSettings:
    if override is None:
        return base
    if isinstance(override, GenerationSettings):
        explicit = override.explicit_fields
        temperature = override.temperature if "temperature" in explicit else base.temperature
        top_p = override.top_p if "top_p" in explicit and override.top_p is not None else base.top_p
        max_tokens = override.max_tokens if "max_tokens" in explicit else base.max_tokens
        seed = override.seed if "seed" in explicit and override.seed is not None else base.seed
        stop = list(override.stop) if "stop" in explicit else list(base.stop)
        stream = override.stream if "stream" in explicit else base.stream
        extra_body = _merge_dict(base.extra_body, override.extra_body) if "extra_body" in explicit else dict(base.extra_body)
        return GenerationSettings(
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            seed=seed,
            stop=stop,
            stream=stream,
            extra_body=extra_body,
        )
    if isinstance(override, dict):
        data: dict[str, Any] = {
            "temperature": base.temperature,
            "top_p": base.top_p,
            "max_tokens": base.max_tokens,
            "seed": base.seed,
            "stop": list(base.stop),
            "stream": base.stream,
            "extra_body": dict(base.extra_body),
        }
        for key, value in override.items():
            if value is None:
                continue
            if key == "extra_body":
                data["extra_body"] = _merge_dict(base.extra_body, value)
            elif key == "stop":
                data["stop"] = list(value)
            else:
                data[key] = value
        return GenerationSettings(
            temperature=data["temperature"],
            top_p=data["top_p"],
            max_tokens=data["max_tokens"],
            seed=data["seed"],
            stop=data["stop"],
            stream=data["stream"],
            extra_body=data["extra_body"],
        )
    raise TypeError(f"Unsupported generation override: {override!r}")


def _merge_profile(
    base: ProfileSettings,
    override: ProfileSettings | dict[str, Any] | None,
) -> ProfileSettings:
    if override is None:
        return base
    if isinstance(override, ProfileSettings):
        explicit = override.explicit_fields
        base_url = override.base_url if "base_url" in explicit else base.base_url
        model = override.model if "model" in explicit and override.model is not None else base.model
        api_key_env = override.api_key_env if "api_key_env" in explicit and override.api_key_env is not None else base.api_key_env
        headers = _merge_dict(base.headers, override.headers) if "headers" in explicit else dict(base.headers)
        context_size = override.context_size if "context_size" in explicit else base.context_size
        system_prompt_reserve = override.system_prompt_reserve if "system_prompt_reserve" in explicit else base.system_prompt_reserve
        chat_template_reserve = override.chat_template_reserve if "chat_template_reserve" in explicit else base.chat_template_reserve
        output_token_reserve = override.output_token_reserve if "output_token_reserve" in explicit else base.output_token_reserve
        max_file_tokens = override.max_file_tokens if "max_file_tokens" in explicit else base.max_file_tokens
        max_summary_tokens = override.max_summary_tokens if "max_summary_tokens" in explicit else base.max_summary_tokens
        connect_timeout_seconds = override.connect_timeout_seconds if "connect_timeout_seconds" in explicit else base.connect_timeout_seconds
        read_timeout_seconds = override.read_timeout_seconds if "read_timeout_seconds" in explicit else base.read_timeout_seconds
        generation = _merge_generation(base.generation, override.generation) if "generation" in explicit else base.generation
        extra_body = _merge_dict(base.extra_body, override.extra_body) if "extra_body" in explicit else dict(base.extra_body)
        return ProfileSettings(
            base_url=base_url,
            model=model,
            api_key_env=api_key_env,
            headers=headers,
            context_size=context_size,
            system_prompt_reserve=system_prompt_reserve,
            chat_template_reserve=chat_template_reserve,
            output_token_reserve=output_token_reserve,
            max_file_tokens=max_file_tokens,
            max_summary_tokens=max_summary_tokens,
            connect_timeout_seconds=connect_timeout_seconds,
            read_timeout_seconds=read_timeout_seconds,
            generation=generation,
            extra_body=extra_body,
        )
    if isinstance(override, dict):
        data = {
            "base_url": base.base_url,
            "model": base.model,
            "api_key_env": base.api_key_env,
            "headers": dict(base.headers),
            "context_size": base.context_size,
            "system_prompt_reserve": base.system_prompt_reserve,
            "chat_template_reserve": base.chat_template_reserve,
            "output_token_reserve": base.output_token_reserve,
            "max_file_tokens": base.max_file_tokens,
            "max_summary_tokens": base.max_summary_tokens,
            "connect_timeout_seconds": base.connect_timeout_seconds,
            "read_timeout_seconds": base.read_timeout_seconds,
            "generation": base.generation,
            "extra_body": dict(base.extra_body),
        }
        for key, value in override.items():
            if value is None:
                continue
            if value is RESET:
                data[key] = None
                continue
            if key == "headers":
                data["headers"] = _merge_dict(base.headers, value)
            elif key == "extra_body":
                data["extra_body"] = _merge_dict(base.extra_body, value)
            elif key == "generation":
                data["generation"] = _merge_generation(base.generation, value)
            elif key in ("base_url", "model", "api_key_env", "context_size", "system_prompt_reserve",
                         "chat_template_reserve", "output_token_reserve", "max_file_tokens",
                         "max_summary_tokens", "connect_timeout_seconds", "read_timeout_seconds"):
                data[key] = value
        return ProfileSettings(
            base_url=data["base_url"],
            model=data["model"],
            api_key_env=data["api_key_env"],
            headers=data["headers"],
            context_size=data["context_size"],
            system_prompt_reserve=data["system_prompt_reserve"],
            chat_template_reserve=data["chat_template_reserve"],
            output_token_reserve=data["output_token_reserve"],
            max_file_tokens=data["max_file_tokens"],
            max_summary_tokens=data["max_summary_tokens"],
            connect_timeout_seconds=data["connect_timeout_seconds"],
            read_timeout_seconds=data["read_timeout_seconds"],
            generation=data["generation"],
            extra_body=data["extra_body"],
        )
    raise TypeError(f"Unsupported profile override: {override!r}")


def _merge_analysis(
    base: AnalysisSettings,
    override: AnalysisSettings | dict[str, Any] | None,
) -> AnalysisSettings:
    if override is None:
        return base
    if isinstance(override, AnalysisSettings):
        explicit = override.explicit_fields
        stage_overrides = dict(base.stage_overrides)
        if "stage_overrides" in explicit:
            for key, gen in override.stage_overrides.items():
                if key in stage_overrides:
                    stage_overrides[key] = _merge_generation(stage_overrides[key], gen)
                else:
                    stage_overrides[key] = copy.deepcopy(gen)
        return AnalysisSettings(
            max_file_description_words=override.max_file_description_words if "max_file_description_words" in explicit else base.max_file_description_words,
            max_directory_description_words=override.max_directory_description_words if "max_directory_description_words" in explicit else base.max_directory_description_words,
            max_project_description_words=override.max_project_description_words if "max_project_description_words" in explicit else base.max_project_description_words,
            stage_overrides=stage_overrides,
        )
    if isinstance(override, dict):
        data: dict[str, Any] = {
            "max_file_description_words": base.max_file_description_words,
            "max_directory_description_words": base.max_directory_description_words,
            "max_project_description_words": base.max_project_description_words,
            "stage_overrides": dict(base.stage_overrides),
        }
        for key, value in override.items():
            if value is None:
                continue
            if key == "stage_overrides":
                stage = dict(data["stage_overrides"])
                for name, gen in value.items():
                    if name in stage:
                        stage[name] = _merge_generation(stage[name], gen)
                    else:
                        stage[name] = copy.deepcopy(gen) if not isinstance(gen, dict) else _merge_generation(GenerationSettings(), gen)
                data["stage_overrides"] = stage
            elif key in ("max_file_description_words", "max_directory_description_words", "max_project_description_words"):
                data[key] = value
        return AnalysisSettings(
            max_file_description_words=data["max_file_description_words"],
            max_directory_description_words=data["max_directory_description_words"],
            max_project_description_words=data["max_project_description_words"],
            stage_overrides=data["stage_overrides"],
        )
    raise TypeError(f"Unsupported analysis override: {override!r}")


def _merge_execution(
    base: ExecutionSettings,
    override: ExecutionSettings | dict[str, Any] | None,
) -> ExecutionSettings:
    if override is None:
        return base
    if isinstance(override, ExecutionSettings):
        explicit = override.explicit_fields
        return ExecutionSettings(
            max_retries=override.max_retries if "max_retries" in explicit else base.max_retries,
            timeout_seconds=override.timeout_seconds if "timeout_seconds" in explicit else base.timeout_seconds,
            connect_timeout_seconds=override.connect_timeout_seconds if "connect_timeout_seconds" in explicit else base.connect_timeout_seconds,
            report_every=override.report_every if "report_every" in explicit else base.report_every,
            parallel_requests=override.parallel_requests if "parallel_requests" in explicit else base.parallel_requests,
        )
    if isinstance(override, dict):
        data: dict[str, Any] = {
            "max_retries": base.max_retries,
            "timeout_seconds": base.timeout_seconds,
            "connect_timeout_seconds": base.connect_timeout_seconds,
            "report_every": base.report_every,
            "parallel_requests": base.parallel_requests,
        }
        for key, value in override.items():
            if value is None:
                continue
            if key in data:
                data[key] = value
        return ExecutionSettings(
            max_retries=data["max_retries"],
            timeout_seconds=data["timeout_seconds"],
            connect_timeout_seconds=data["connect_timeout_seconds"],
            report_every=data["report_every"],
            parallel_requests=data["parallel_requests"],
        )
    raise TypeError(f"Unsupported execution override: {override!r}")


def _merge_output(
    base: OutputSettings,
    override: OutputSettings | dict[str, Any] | None,
) -> OutputSettings:
    if override is None:
        return base
    if isinstance(override, OutputSettings):
        explicit = override.explicit_fields
        return OutputSettings(
            map_path=override.map_path if "map_path" in explicit else base.map_path,
            overview_path=override.overview_path if "overview_path" in explicit else base.overview_path,
            generate_overview=override.generate_overview if "generate_overview" in explicit else base.generate_overview,
        )
    if isinstance(override, dict):
        data = {
            "map_path": base.map_path,
            "overview_path": base.overview_path,
            "generate_overview": base.generate_overview,
        }
        for key, value in override.items():
            if value is None:
                continue
            if key in data:
                data[key] = value
        return OutputSettings(
            map_path=data["map_path"],
            overview_path=data["overview_path"],
            generate_overview=data["generate_overview"],
        )
    raise TypeError(f"Unsupported output override: {override!r}")


def _merge_scan(
    base: ScanSettings,
    override: ScanSettings | dict[str, Any] | None,
) -> ScanSettings:
    if override is None:
        return base
    if isinstance(override, ScanSettings):
        explicit = override.explicit_fields
        return ScanSettings(
            include=list(override.include) if "include" in explicit else list(base.include),
            exclude=list(override.exclude) if "exclude" in explicit else list(base.exclude),
            disable_default_excludes=override.disable_default_excludes if "disable_default_excludes" in explicit else base.disable_default_excludes,
            follow_symlinks=override.follow_symlinks if "follow_symlinks" in explicit else base.follow_symlinks,
        )
    if isinstance(override, dict):
        data = {
            "include": list(base.include),
            "exclude": list(base.exclude),
            "disable_default_excludes": base.disable_default_excludes,
            "follow_symlinks": base.follow_symlinks,
        }
        for key, value in override.items():
            if value is None:
                continue
            if key == "include" or key == "exclude":
                data[key] = list(value)
            elif key in ("disable_default_excludes", "follow_symlinks"):
                data[key] = value
        return ScanSettings(
            include=data["include"],
            exclude=data["exclude"],
            disable_default_excludes=data["disable_default_excludes"],
            follow_symlinks=data["follow_symlinks"],
        )
    raise TypeError(f"Unsupported scan override: {override!r}")


def merge_configs(
    defaults: AppConfig,
    file_config: AppConfig | None,
    profile_override: ProfileSettings | None,
    cli_overrides: dict[str, object],
) -> AppConfig:
    merged: AppConfig = copy.deepcopy(defaults)

    # Apply file config.
    if file_config is not None:
        profiles: dict[str, ProfileSettings] = dict(merged.profiles)
        for key, profile in file_config.profiles.items():
            if key in profiles:
                profiles[key] = _merge_profile(profiles[key], profile)
            else:
                profiles[key] = copy.deepcopy(profile)
        merged = AppConfig(
            default_profile=file_config.default_profile if "default_profile" in file_config.explicit_fields else merged.default_profile,
            profiles=profiles,
            analysis=_merge_analysis(merged.analysis, file_config.analysis),
            execution=_merge_execution(merged.execution, file_config.execution),
            output=_merge_output(merged.output, file_config.output),
            scan=_merge_scan(merged.scan, file_config.scan),
        )

    # Apply profile override to the selected profile.
    if profile_override is not None:
        key = merged.default_profile
        if key is None:
            if len(merged.profiles) == 1:
                key = next(iter(merged.profiles))
            else:
                key = None
        if key is not None and key in merged.profiles:
            merged = AppConfig(
                default_profile=merged.default_profile,
                profiles={
                    k: (_merge_profile(v, profile_override) if k == key else v)
                    for k, v in merged.profiles.items()
                },
                analysis=merged.analysis,
                execution=merged.execution,
                output=merged.output,
                scan=merged.scan,
            )

    # Apply CLI overrides.
    if cli_overrides:
        merged = copy.deepcopy(merged)
        default_profile = cli_overrides.get("default_profile")
        if default_profile is not None:
            merged_default_profile = default_profile
        else:
            merged_default_profile = merged.default_profile

        analysis = cli_overrides.get("analysis")
        merged_analysis = _merge_analysis(merged.analysis, analysis) if analysis is not None else merged.analysis

        execution = cli_overrides.get("execution")
        merged_execution = _merge_execution(merged.execution, execution) if execution is not None else merged.execution

        output = cli_overrides.get("output")
        merged_output = _merge_output(merged.output, output) if output is not None else merged.output

        scan = cli_overrides.get("scan")
        merged_scan = _merge_scan(merged.scan, scan) if scan is not None else merged.scan

        merged_profiles: dict[str, ProfileSettings] = dict(merged.profiles)
        profiles_override = cli_overrides.get("profiles")
        if profiles_override is not None and isinstance(profiles_override, dict):
            for key, value in profiles_override.items():
                if key in merged_profiles:
                    merged_profiles[key] = _merge_profile(merged_profiles[key], value)
                else:
                    if isinstance(value, ProfileSettings):
                        merged_profiles[key] = copy.deepcopy(value)
                    else:
                        merged_profiles[key] = _merge_profile(
                            ProfileSettings(
                                base_url="",
                                model=None,
                                api_key_env=None,
                                headers={},
                                context_size=0,
                                system_prompt_reserve=0,
                                chat_template_reserve=0,
                                output_token_reserve=0,
                                max_file_tokens=0,
                                max_summary_tokens=0,
                                connect_timeout_seconds=0.0,
                                read_timeout_seconds=0.0,
                                generation=GenerationSettings(),
                                extra_body={},
                            ),
                            value,
                        )

        selected_key = merged_default_profile
        if selected_key is None:
            if len(merged_profiles) == 1:
                selected_key = next(iter(merged_profiles))
        if selected_key is not None and selected_key in merged_profiles:
            profile_override_fields: dict[str, Any] = {}
            for key in (
                "model", "base_url", "api_key_env", "headers", "context_size",
                "system_prompt_reserve", "chat_template_reserve",
                "output_token_reserve", "max_file_tokens", "max_summary_tokens",
                "connect_timeout_seconds", "read_timeout_seconds",
                "generation", "extra_body",
            ):
                if key in cli_overrides:
                    profile_override_fields[key] = cli_overrides[key]
            if profile_override_fields:
                merged_profiles = {
                    k: (_merge_profile(v, profile_override_fields) if k == selected_key else v)
                    for k, v in merged_profiles.items()
                }

        merged = AppConfig(
            default_profile=merged_default_profile,
            profiles=merged_profiles,
            analysis=merged_analysis,
            execution=merged_execution,
            output=merged_output,
            scan=merged_scan,
        )

    return merged
