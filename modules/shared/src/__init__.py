"""qwen-web-arwaky shared kernel package.

The shared kernel is the set of items consumed by MORE THAN ONE feature
module. Anything with a single consumer lives flat in that consumer's own
``modules/<feature>/src/`` package — never here.

Layer is identified by the filename prefix (``taxonomy_*``, ``utility_*``,
``contract_*``, ...), never by directory path; the shared kernel is one flat
package root after the PR #1808 re-scope (AES701 re-scoped Shared-Crate
Purity). Cross-feature contracts and shared taxonomies now live in their
owning feature crate's ``src/`` — see the import re-pointing in the
individual feature packages.

Files kept in this package are the ones whose symbols are imported by two or
more of the twelve feature modules (browser, cli, config, jobs, logging, mcp,
prompt, prompt_runtime, session, swarm, tui, update). The consumer sets,
verified by AST scan across the codebase at the time of this migration:

- ``taxonomy_core_vo``        — 12+ modules
- ``taxonomy_core_constant``  — 12 modules
- ``taxonomy_core_error``    — 8 modules
- ``taxonomy_core_event``    — 6 modules
- ``taxonomy_core_entity``   — 5 modules
- ``utility_core_version``   — 3 modules
- ``utility_logger_factory`` — 7 modules
- ``utility_io_writer``      — 5 modules
- ``utility_core_prompt_template`` — 6 modules
- ``utility_response_normalizer``  — 4 modules
- ``utility_core_status``    — 3 modules
- ``utility_core_env``       — 4 modules
- ``utility_core_capacity``  — 3 modules
- ``utility_config_app_factory``   — 3 modules
- ``utility_dom_helper``     — 3 modules
- ``utility_browser_session_check``— 3 modules
- ``utility_dom_query``      — 2 modules
- ``utility_session_cloner`` — 2 modules
- ``utility_update_chromium``— 3 modules (config + cli + update)

Anything else — single-consumer utilities and every feature-specific
contract/taxonomy — was moved flat into its owning ``modules/<feature>/src/``.
"""

from __future__ import annotations

# ─── Taxonomy: constants ──────────────────────────────────────
from .taxonomy_core_constant import (
    AUTH_KEYWORDS,
    BASE_DIR,
    CHALLENGE_KEYWORDS,
    CHAT_URL,
    COMBINED_MESSAGE_SELECTOR,
    DEFAULT_JOBS_DIR,
    DEFAULT_LOG,
    DEFAULT_METADATA_DIR,
    DEFAULT_OUTPUT,
    DEFAULT_SESSION,
    DEFAULT_SESSION_OLD,
    DEFAULT_VENV,
    DIRECT_PROMPT_STEM,
    FALSE_VALUES,
    INPUT_SELECTORS,
    JS_COUNT_TURNS,
    JS_GET_RESPONSE_TEXT,
    LOGIN_FORM_SELECTORS,
    MAX_ATTEMPTS,
    MESSAGE_SELECTORS,
    NEW_CHAT_SELECTORS,
    RATE_LIMIT_KEYWORDS,
    RETRY_BASE_DELAY_SEC,
    SD_NOTIFY_READY,
    SD_NOTIFY_RELOADING,
    SD_NOTIFY_STOPPING,
    SEND_DISABLED_SELECTORS,
    SEND_SELECTORS,
    SERVICE_NAME,
    SESSION_EXPIRED_BANNER_SELECTORS,
    SESSION_EXPIRED_KEYWORDS,
    STATUS_GLYPHS,
    STOP_BUTTON_SELECTORS,
    SWARM_OUTPUT_ROOT,
    TEXTAREA_SELECTOR,
    THINKING_CARD_TEXT_MARKERS,
    TRUE_VALUES,
    USER_COMBINED_SELECTOR,
    USER_MESSAGE_SELECTORS,
    XDG_CACHE_HOME,
    XDG_CONFIG_HOME,
    XDG_DATA_HOME,
    XDG_SKILL_MD,
    XDG_STATE_HOME,
)

# ─── Taxonomy: entities ───────────────────────────────────────
from .taxonomy_core_entity import CircuitBreaker, LifecycleEmitter, LifecycleGate, LifecycleState, RateLimiter

# ─── Taxonomy: domain errors ──────────────────────────────────
from .taxonomy_core_error import (
    AuthRequiredError,
    BrowserLaunchError,
    CircuitBreakerOpenError,
    ElementNotFoundError,
    ErrorCategory,
    FileUploadError,
    FileValidationError,
    NetworkTimeoutError,
    OutputValidationError,
    OutputWriteError,
    PipelineError,
    PromptInjectionError,
    QuarantineError,
    QwenCliError,
    RateLimitError,
    ResponseDetectionTimeoutError,
    SendDispatchError,
    StuckDetectedError,
    UIInteractionError,
    UploadFailureError,
    UploadTimeoutError,
)

# ─── Taxonomy: events ─────────────────────────────────────────
from .taxonomy_core_event import (
    EVENT_DESCRIPTIONS,
    EVENT_DISPATCH_ACKNOWLEDGED,
    EVENT_DOCUMENT_PARSED,
    EVENT_FAILED,
    EVENT_FILE_UPLOADED,
    EVENT_GENERATION_FINISHED,
    EVENT_LOGIN_VERIFIED,
    EVENT_MODEL_VERIFIED,
    EVENT_NETWORK_RECONNECTING,
    EVENT_ORDER,
    EVENT_OUTPUT_COPIED,
    EVENT_PROMPT_INJECTED,
    EVENT_SEND_CLICKED,
    EVENT_SESSION_EXPIRED,
    EVENT_SESSION_RENEWED,
    EVENT_STREAMING_GENERATION,
    EVENT_THINKING_STARTED,
    EVENT_WEB_LOADED,
    PIPELINE_EVENT_SEQUENCE,
    CallbackRegistry,
    EventDetails,
    EventMessage,
    LifecycleCallback,
    LifecycleEvent,
    QwenEventType,
)

# ─── Taxonomy: core VOs ───────────────────────────────────────
from .taxonomy_core_vo import (
    DEFAULT_INJECTOR_CONFIG,
    DEFAULT_SAVER_CONFIG,
    DEFAULT_SENDER_CONFIG,
    DEFAULT_UPLOAD_CONFIG,
    AppConfig,
    AsyncRunFlag,
    AtomicWriteFlag,
    BackoffDelaySec,
    BrowserConfig,
    CardRenderTimeoutMs,
    ChromeProfile,
    ClickTimeoutMs,
    ConfigPath,
    DisableSandboxFlag,
    DropdownTimeoutMs,
    Environment,
    FileChooserTimeoutMs,
    FilePath,
    GenerateSidecarFlag,
    HeadlessFlag,
    InjectorConfig,
    InputChars,
    InputPath,
    JobId,
    JobLimit,
    JobRecord,
    MaxRetries,
    MCPServerConfig,
    MCPToolResponse,
    MessageCount,
    MinTextLength,
    Mode,
    ObservabilityConfig,
    OptionTimeoutMs,
    OutputChars,
    OutputMetadata,
    OutputPath,
    PollIntervalSec,
    ProcessingOutcome,
    ProcessingStatus,
    PromptText,
    QwenClientConfig,
    ResponseText,
    RunContext,
    RunContextId,
    RunId,
    RunIdHex,
    SaverConfig,
    SenderConfig,
    ServerName,
    ServiceName,
    StabilityChecks,
    StabilityCount,
    StatusRecordVO,
    StreamerConfig,
    TimeoutSec,
    TryEnterKeyFallbackFlag,
    TypingDelayMs,
    UploadConfig,
    UserAgent,
    WaitTimeoutMs,
)

# ─── Utility: response ────────────────────────────────────────
from .utility_response_normalizer import (
    detect_processing_failure,
    error_response,
    safe_handle,
    success_response,
)

__all__ = [
    # VOs
    "AsyncRunFlag",
    "AtomicWriteFlag",
    "BackoffDelaySec",
    "CardRenderTimeoutMs",
    "ChromeProfile",
    "ClickTimeoutMs",
    "ConfigPath",
    "DisableSandboxFlag",
    "DropdownTimeoutMs",
    "Environment",
    "ErrorCategory",
    "FileChooserTimeoutMs",
    "FilePath",
    "GenerateSidecarFlag",
    "HeadlessFlag",
    "InputChars",
    "InputPath",
    "JobId",
    "JobLimit",
    "JobRecord",
    "MaxRetries",
    "MessageCount",
    "MinTextLength",
    "Mode",
    "OptionTimeoutMs",
    "OutputChars",
    "OutputPath",
    "PollIntervalSec",
    "ProcessingOutcome",
    "ProcessingStatus",
    "PromptText",
    "ResponseText",
    "RunContext",
    "RunContextId",
    "RunId",
    "RunIdHex",
    "ServerName",
    "ServiceName",
    "StabilityChecks",
    "StabilityCount",
    "StatusRecordVO",
    "TimeoutSec",
    "TryEnterKeyFallbackFlag",
    "TypingDelayMs",
    "UserAgent",
    "WaitTimeoutMs",
    # Events
    "QwenEventType",
    "LifecycleEvent",
    "LifecycleCallback",
    "EVENT_DESCRIPTIONS",
    "EVENT_NETWORK_RECONNECTING",
    "EVENT_WEB_LOADED",
    "EVENT_FILE_UPLOADED",
    "EVENT_PROMPT_INJECTED",
    "EVENT_DOCUMENT_PARSED",
    "EVENT_FAILED",
    "EVENT_SEND_CLICKED",
    "EVENT_DISPATCH_ACKNOWLEDGED",
    "EVENT_THINKING_STARTED",
    "EVENT_STREAMING_GENERATION",
    "EVENT_GENERATION_FINISHED",
    "EVENT_LOGIN_VERIFIED",
    "EVENT_MODEL_VERIFIED",
    "EVENT_SESSION_EXPIRED",
    "EVENT_SESSION_RENEWED",
    "EVENT_OUTPUT_COPIED",
    "PIPELINE_EVENT_SEQUENCE",
    "EVENT_ORDER",
    "STATUS_GLYPHS",
    "CallbackRegistry",
    "EventDetails",
    "EventMessage",
    # Config VOs
    "AppConfig",
    "BrowserConfig",
    "InjectorConfig",
    "UploadConfig",
    "SenderConfig",
    "StreamerConfig",
    "SaverConfig",
    "QwenClientConfig",
    "ObservabilityConfig",
    "MCPServerConfig",
    "MCPToolResponse",
    "OutputMetadata",
    "DEFAULT_UPLOAD_CONFIG",
    "DEFAULT_INJECTOR_CONFIG",
    "DEFAULT_SENDER_CONFIG",
    "DEFAULT_SAVER_CONFIG",
    # Errors
    "QwenCliError",
    "AuthRequiredError",
    "PromptInjectionError",
    "RateLimitError",
    "CircuitBreakerOpenError",
    "BrowserLaunchError",
    "ElementNotFoundError",
    "NetworkTimeoutError",
    "OutputValidationError",
    "ResponseDetectionTimeoutError",
    "StuckDetectedError",
    "FileUploadError",
    "FileValidationError",
    "UploadFailureError",
    "UploadTimeoutError",
    "UIInteractionError",
    "PipelineError",
    "QuarantineError",
    "SendDispatchError",
    "OutputWriteError",
    # Constants
    "BASE_DIR",
    "CHAT_URL",
    "SERVICE_NAME",
    "XDG_DATA_HOME",
    "XDG_STATE_HOME",
    "XDG_CACHE_HOME",
    "XDG_CONFIG_HOME",
    "DEFAULT_OUTPUT",
    "DEFAULT_LOG",
    "DEFAULT_METADATA_DIR",
    "DEFAULT_SESSION",
    "DEFAULT_SESSION_OLD",
    "DEFAULT_VENV",
    "DEFAULT_JOBS_DIR",
    "DIRECT_PROMPT_STEM",
    "SWARM_OUTPUT_ROOT",
    "XDG_SKILL_MD",
    "MAX_ATTEMPTS",
    "SD_NOTIFY_READY",
    "SD_NOTIFY_STOPPING",
    "SD_NOTIFY_RELOADING",
    "TEXTAREA_SELECTOR",
    "NEW_CHAT_SELECTORS",
    "INPUT_SELECTORS",
    "SEND_SELECTORS",
    "MESSAGE_SELECTORS",
    "AUTH_KEYWORDS",
    "FALSE_VALUES",
    "TRUE_VALUES",
    "LOGIN_FORM_SELECTORS",
    "CHALLENGE_KEYWORDS",
    "SESSION_EXPIRED_KEYWORDS",
    "SESSION_EXPIRED_BANNER_SELECTORS",
    "STOP_BUTTON_SELECTORS",
    "SEND_DISABLED_SELECTORS",
    "USER_MESSAGE_SELECTORS",
    "USER_COMBINED_SELECTOR",
    "COMBINED_MESSAGE_SELECTOR",
    "JS_GET_RESPONSE_TEXT",
    "THINKING_CARD_TEXT_MARKERS",
    "JS_COUNT_TURNS",
    "RATE_LIMIT_KEYWORDS",
    "RETRY_BASE_DELAY_SEC",
    # Entities
    "CircuitBreaker",
    "RateLimiter",
    "LifecycleState",
    "LifecycleGate",
    # Events
    "LifecycleEmitter",
    # Utilities
    "detect_processing_failure",
    "error_response",
    "safe_handle",
    "success_response",
    "extract_prompt_text",
    "strip_input_from_output",
    "should_process_file",
    "list_input_files",
    "cleanup_empty_dirs",
    "validate_response_content",
    "validate_file",
    "strip_ui_noise",
    "utc_now_iso",
    "ErrorCategory",
    "exit_code_for",
    "should_treat_as_new_response",
    "is_stability_satisfied",
]

# ─── Flat module re-exports ─────────────────────────────────────────────────
# Re-export every module that lives directly under this package as an
# attribute of modules.shared.src, so that
# `from modules.shared.src import <module>` keeps working after the
# sub-folders were flattened. Each re-export below imports the module
# directly from this package root, not from a subdirectory.
from . import (
    taxonomy_core_constant as taxonomy_core_constant,
)
from . import (
    taxonomy_core_entity as taxonomy_core_entity,
)
from . import (
    taxonomy_core_error as taxonomy_core_error,
)
from . import (
    taxonomy_core_event as taxonomy_core_event,
)
from . import (
    taxonomy_core_vo as taxonomy_core_vo,
)
from . import (
    utility_browser_session_check as utility_browser_session_check,
)
from . import (
    utility_config_app_factory as utility_config_app_factory,
)
from . import (
    utility_core_capacity as utility_core_capacity,
)
from . import (
    utility_core_env as utility_core_env,
)
from . import (
    utility_core_prompt_template as utility_core_prompt_template,
)
from . import (
    utility_core_status as utility_core_status,
)
from . import (
    utility_core_version as utility_core_version,
)
from . import (
    utility_dom_helper as utility_dom_helper,
)
from . import (
    utility_dom_query as utility_dom_query,
)
from . import (
    utility_io_writer as utility_io_writer,
)
from . import (
    utility_logger_factory as utility_logger_factory,
)
from . import (
    utility_response_normalizer as utility_response_normalizer,
)
from . import (
    utility_session_cloner as utility_session_cloner,
)
