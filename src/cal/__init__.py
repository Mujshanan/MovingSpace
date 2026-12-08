"""CAL: Certified Automation Loop — verification and lifecycle kernel."""
from .contracts import (
    ExecutionResult,
    ExecutionStatus,
    RunRecord,
    TaskSpec,
    Verdict,
    VerificationResult,
    content_hash,
)
from .engine import CALEngine, RegistryExecutor, Verifier
from .governance import (\n    AuthorizationDenied,\n    AuthorizationEvent,\n    AuthorizationGrant,\n    AuthorizationService,\n    OverrideAction,\n    OverrideController,\n    OverrideEvent,\n    OverrideOutcome,\n    VersionManifest,\n)\nfrom .lifecycle import (
    AdapterCapabilities,
    InvalidTransition,
    LifecycleEvent,
    RetryPolicy,
    TaskLifecycle,
    TaskState,
)

__all__ = [
    "AdapterCapabilities",\n    "AuthorizationDenied",\n    "AuthorizationEvent",\n    "AuthorizationGrant",\n    "AuthorizationService",
    "CALEngine",
    "ExecutionResult",
    "ExecutionStatus",
    "InvalidTransition",
    "LifecycleEvent",
    "OverrideAction",\n    "OverrideController",\n    "OverrideEvent",\n    "OverrideOutcome",\n    "RegistryExecutor",
    "RetryPolicy",
    "RunRecord",
    "TaskLifecycle",
    "TaskSpec",
    "TaskState",
    "Verdict",
    "VerificationResult",\n    "VersionManifest",
    "Verifier",
    "content_hash",
]

__version__ = "0.3.0"
