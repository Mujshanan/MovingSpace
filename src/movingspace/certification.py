"""Evidence-aware wrapper for the current Woodbury output-bound candidate."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .benchmark import SpringCube


class VerificationStatus(str, Enum):
    NUMERICAL_CANDIDATE_ONLY = "numerical_candidate_only"
    CONDITIONS_NOT_MET = "conditions_not_met"


@dataclass(frozen=True)
class EnclosureCandidate:
    lower: float | None
    upper: float | None
    radius: float | None
    contraction_number: float
    coercivity_diagnostic: float
    status: VerificationStatus
    evidence_level: str = "floating_point_diagnostic"
    rigorous: bool = False


def certify_compliance_sensitivity(
    model: SpringCube,
) -> EnclosureCandidate:
    """Compute a *candidate*, never label floating-point bounds as rigorous.

    The Lean theorem proves the abstract inequality once its hypotheses and
    numerical factor bounds are supplied. This wrapper currently evaluates
    those factors with ordinary floating-point routines.
    """
    raw = model._reference_adapter.local_enclosure_candidate()
    status = (
        VerificationStatus.NUMERICAL_CANDIDATE_ONLY
        if raw.conditions_pass
        else VerificationStatus.CONDITIONS_NOT_MET
    )
    return EnclosureCandidate(
        lower=raw.lower,
        upper=raw.upper,
        radius=raw.radius,
        contraction_number=raw.contraction_number,
        coercivity_diagnostic=raw.coercivity_lower_bound,
        status=status,
    )
