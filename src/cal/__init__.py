"""CAL: Certified Automation Loop — verification, lifecycle, and governance kernel."""
from .anchoring import (\n    AnchorProvider, AnchorReceipt, Ed25519Signer, EvidenceExport,\n    EvidenceExportVerification, KeyRotationRecord, LedgerCheckpoint,\n    append_key_rotation, publish_checkpoint, verify_anchor_receipt, verify_checkpoint,\n)\nfrom .attestation import ArtifactAttestation, ArtifactDigest, ArtifactVerification
from .contracts import (
    ExecutionResult, ExecutionStatus, RunRecord, TaskSpec, Verdict,
    VerificationResult, content_hash,
)
from .engine import CALEngine, IncompleteRun, RegistryExecutor, Verifier
from .governance import (
    AuthorizationDenied, AuthorizationEvent, AuthorizationGrant, AuthorizationService,
    OverrideAction, OverrideController, OverrideEvent, OverrideOutcome, VersionManifest,
)
from .ledger import (
    EvidenceLedger, LedgerEvent, LedgerVerification, ProcessClosureVerification,
    RunClosureVerification,
)
from .runtime import RuntimeAttestation, RuntimeFileMeasurement, RuntimeVerification
from .supervisor import (
    BundleFile, ExecutionBundle, ExecutionReceipt, StagedBundle, SupervisedProcessRunner,
)
from .lifecycle import (
    AdapterCapabilities, InvalidTransition, LifecycleEvent, RetryPolicy, TaskLifecycle, TaskState,
)

__all__ = [
    "AdapterCapabilities", "AnchorProvider", "AnchorReceipt", "Ed25519Signer",\n    "EvidenceExport", "EvidenceExportVerification", "KeyRotationRecord", "LedgerCheckpoint",\n    "append_key_rotation", "publish_checkpoint", "verify_anchor_receipt", "verify_checkpoint", "ArtifactAttestation", "ArtifactDigest", "ArtifactVerification",
    "AuthorizationDenied", "AuthorizationEvent", "AuthorizationGrant", "AuthorizationService",
    "BundleFile", "CALEngine", "ExecutionBundle", "ExecutionReceipt", "ExecutionResult",
    "ExecutionStatus", "EvidenceLedger", "IncompleteRun", "InvalidTransition", "LedgerEvent",
    "LedgerVerification", "ProcessClosureVerification", "LifecycleEvent", "OverrideAction", "OverrideController",
    "OverrideEvent", "OverrideOutcome", "RegistryExecutor", "RetryPolicy", "RunClosureVerification",
    "RunRecord", "RuntimeAttestation", "RuntimeFileMeasurement", "RuntimeVerification",
    "StagedBundle", "SupervisedProcessRunner", "TaskLifecycle", "TaskSpec", "TaskState",
    "Verdict", "VerificationResult", "VersionManifest", "Verifier", "content_hash",
]

__version__ = "0.11.0"
