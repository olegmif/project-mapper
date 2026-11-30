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
