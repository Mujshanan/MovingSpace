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
    "CALEngine",
    "ExecutionResult",
    "ExecutionStatus",
    "InvalidTransition",
    "LifecycleEvent",
    "RegistryExecutor",
    "RetryPolicy",
    "RunRecord",
    "TaskLifecycle",
    "TaskSpec",
    "TaskState",
    "Verdict",
    "VerificationResult",
    "Verifier",
    "content_hash",
]

__version__ = "0.2.0"
