"""CAL: Certified Automation Loop — initial execution kernel."""
from .contracts import (
    ExecutionResult,
    ExecutionStatus,
    RunRecord,
    TaskSpec,
    VerificationResult,
    Verdict,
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
    "VerificationResult",
    "Verifier",
    "Verdict",
    "content_hash",
]

__version__ = "0.1.0"
