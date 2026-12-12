"""Total, fail-closed verdict resolution for CAL-VERDICT-001.

The resolver is deliberately pure: it performs no engineering calculation,
I/O, evidence retrieval, or state mutation. GHRS_RESET is a disposition,
not a structural verification verdict.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CheckStatus(str, Enum):
    OK = "OK"
    VIOLATED = "VIOLATED"
    INDETERMINATE = "INDETERMINATE"


class GateDecision(str, Enum):
    ABSTAIN = "ABSTAIN"
    GHRS_RESET = "GHRS_RESET"
    FAIL = "FAIL"
    PASS = "PASS"


@dataclass(frozen=True, slots=True)
class GatePremises:
    """Explicit authorization to evaluate a non-empty, complete check set."""

    scope_id: str
    applicable: bool
    evidence_complete: bool
    reset_required: bool = False


@dataclass(frozen=True, slots=True)
class GateResult:
    decision: GateDecision
    reason_code: str
    check_count: int


def resolve_gate(
    premises: GatePremises,
    checks: tuple[CheckStatus, ...],
) -> GateResult:
    """Resolve with precedence ABSTAIN > GHRS_RESET > FAIL > PASS.

    Invalid/missing premises, an empty check set, or an unknown check status
    abstain. A reset disposition takes precedence over a bound violation,
    because the reuse state must be reset before that result can be accepted.
    """
    if not isinstance(premises, GatePremises):
        return GateResult(GateDecision.ABSTAIN, "PREMISES_MISSING_OR_INVALID", 0)

    if (
        not isinstance(premises.scope_id, str)
        or not premises.scope_id.strip()
        or type(premises.applicable) is not bool
        or type(premises.evidence_complete) is not bool
        or type(premises.reset_required) is not bool
    ):
        return GateResult(GateDecision.ABSTAIN, "PREMISES_MISSING_OR_INVALID", 0)

    if not premises.applicable:
        return GateResult(GateDecision.ABSTAIN, "SCOPE_NOT_APPLICABLE", len(checks) if isinstance(checks, tuple) else 0)

    if not premises.evidence_complete:
        return GateResult(GateDecision.ABSTAIN, "EVIDENCE_INCOMPLETE", len(checks) if isinstance(checks, tuple) else 0)

    if not isinstance(checks, tuple) or not checks:
        return GateResult(GateDecision.ABSTAIN, "CHECK_SET_EMPTY_OR_INVALID", 0)

    if any(not isinstance(status, CheckStatus) for status in checks):
        return GateResult(GateDecision.ABSTAIN, "CHECK_STATUS_INVALID", len(checks))

    if CheckStatus.INDETERMINATE in checks:
        return GateResult(GateDecision.ABSTAIN, "CHECK_INDETERMINATE", len(checks))

    if premises.reset_required:
        return GateResult(GateDecision.GHRS_RESET, "REUSE_GATE_RESET_REQUIRED", len(checks))

    if CheckStatus.VIOLATED in checks:
        return GateResult(GateDecision.FAIL, "ENGINEERING_BOUND_VIOLATED", len(checks))

    return GateResult(GateDecision.PASS, "ALL_REQUIRED_CHECKS_OK", len(checks))
