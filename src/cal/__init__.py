"""CAL: Certified Automation Loop — initial execution kernel."""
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

__all__ = [
    "CALEngine",
    "ExecutionResult",
    "ExecutionStatus",
    "RegistryExecutor",
    "RunRecord",
    "TaskSpec",
    "Verdict",
    "VerificationResult",
    "Verifier",
    "content_hash",
]

__version__ = "0.1.0"
