"""Python bridge from a numerical certificate to GHRS workflow governance.

This is a governance adapter. It does not calculate or validate a FEM
certificate; a domain adapter must supply the certificate quantities and
justify their mathematical bounds independently.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import math
from dataclasses import replace

from benchmarks.ghrs_multistage import (
    GateReport, KernelState, WorkflowState, TransitionResult,
    evaluate_candidate,
)

class CheckResult(str, Enum):
    CORRECT = "correct"
    REJECT = "reject"
    ABSTAIN = "abstain"

@dataclass(frozen=True)
class CertificateEvidence:
    error: float
    cert_bound: float
    rho: float
    residual: float
    enclosure_radius: float
    budget_used: float
    budget_cap: float
    tolerance: float

def check_certificate(c: CertificateEvidence) -> CheckResult:
    values = (c.error, c.cert_bound, c.rho, c.residual,
              c.enclosure_radius, c.budget_used, c.budget_cap, c.tolerance)
    if not all(math.isfinite(x) for x in values):
        return CheckResult.REJECT
    if c.budget_used > c.budget_cap:
        return CheckResult.ABSTAIN
    if min(values) < 0 or c.rho >= 1:
        return CheckResult.REJECT
    if c.error > c.cert_bound:
        return CheckResult.REJECT
    if c.cert_bound > c.residual / (1.0 - c.rho) + c.enclosure_radius:
        return CheckResult.REJECT
    if c.cert_bound > c.tolerance:
        return CheckResult.REJECT
    return CheckResult.CORRECT

@dataclass(frozen=True)
class AdapterResult:
    certificate_result: CheckResult
    transition: TransitionResult

class GHRSWorkflowAdapter:
    """Apply certificate checking before the GHRS transition decision."""
    def evaluate(self, state: KernelState, proposed: WorkflowState,
                 gates: GateReport, certificate: CertificateEvidence,
                 *, mandatory_failure: bool, step_index: int) -> AdapterResult:
        if state.abstained:
            transition = evaluate_candidate(
                state, proposed, gates, mandatory_failure=True, step_index=step_index
            )
            return AdapterResult(CheckResult.ABSTAIN, transition)

        cert_result = check_certificate(certificate)
        # Independent certificate acceptance is required for the evidence gate.
        effective_gates = replace(gates, evidence=(gates.evidence and
                                                   cert_result is CheckResult.CORRECT))
        fatal = mandatory_failure or cert_result is CheckResult.ABSTAIN
        transition = evaluate_candidate(
            state, proposed, effective_gates,
            mandatory_failure=fatal, step_index=step_index
        )
        return AdapterResult(cert_result, transition)
