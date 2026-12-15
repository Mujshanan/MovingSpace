"""CAL: Certified Automation Loop — verification, lifecycle, and governance kernel."""
from .attestation import ArtifactAttestation, ArtifactDigest, ArtifactVerification
from .contracts import (
    ExecutionResult, ExecutionStatus, RunRecord, TaskSpec, Verdict,
    VerificationResult, content_hash,
)
from .engine import CALEngine, IncompleteRun, RegistryExecutor, Verifier
from .external_assurance import ExternalAssuranceService, serve_stdio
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
from .revision_transfer import (
    CRTAction, CRTDecision, CertificateTransferGuard, ReusableCertificate,
    RevisionState, TransferOutcome,
)
from .lifecycle import (
    AdapterCapabilities, InvalidTransition, LifecycleEvent, RetryPolicy, TaskLifecycle, TaskState,
)

__all__ = [
    "AdapterCapabilities", "ArtifactAttestation", "ArtifactDigest", "ArtifactVerification",
    "CRTAction", "CRTDecision", "CertificateTransferGuard", "ReusableCertificate",
    "RevisionState", "TransferOutcome",
    "AuthorizationDenied", "AuthorizationEvent", "AuthorizationGrant", "AuthorizationService",
    "BundleFile", "CALEngine", "ExecutionBundle", "ExecutionReceipt", "ExecutionResult",
    "ExecutionStatus", "EvidenceLedger", "ExternalAssuranceService", "IncompleteRun", "InvalidTransition", "LedgerEvent",
    "LedgerVerification", "ProcessClosureVerification", "LifecycleEvent", "OverrideAction", "OverrideController",
    "OverrideEvent", "OverrideOutcome", "RegistryExecutor", "RetryPolicy", "RunClosureVerification",
    "RunRecord", "RuntimeAttestation", "RuntimeFileMeasurement", "RuntimeVerification",
    "StagedBundle", "SupervisedProcessRunner", "TaskLifecycle", "TaskSpec", "TaskState",
    "Verdict", "VerificationResult", "VersionManifest", "Verifier", "content_hash", "serve_stdio",
]

__version__ = "0.10.0"
