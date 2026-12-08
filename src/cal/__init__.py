"""CAL: Certified Automation Loop — verification, lifecycle, and governance kernel."""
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
from .governance import (
    AuthorizationDenied,
    AuthorizationEvent,
    AuthorizationGrant,
    AuthorizationService,
    OverrideAction,
    OverrideController,
    OverrideEvent,
    OverrideOutcome,
    VersionManifest,
)
from .ledger import EvidenceLedger, LedgerEvent, LedgerVerification
from .lifecycle import (
    AdapterCapabilities,
    InvalidTransition,
    LifecycleEvent,
    RetryPolicy,
    TaskLifecycle,
    TaskState,
)

__all__ = [
    "AdapterCapabilities",
    "AuthorizationDenied",
    "AuthorizationEvent",
    "AuthorizationGrant",
    "AuthorizationService",
    "CALEngine",
    "ExecutionResult",
    "ExecutionStatus",\n    "EvidenceLedger",
    "InvalidTransition",
    "LedgerEvent",\n    "LedgerVerification",\n    "LifecycleEvent",
    "OverrideAction",
    "OverrideController",
    "OverrideEvent",
    "OverrideOutcome",
    "RegistryExecutor",
    "RetryPolicy",
    "RunRecord",
    "TaskLifecycle",
    "TaskSpec",
    "TaskState",
    "Verdict",
    "VerificationResult",
    "VersionManifest",
    "Verifier",
    "content_hash",
]

__version__ = "0.4.0"
