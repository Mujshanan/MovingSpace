"""MovingSpace: structural sensitivity analysis with evidence-aware results."""

from .benchmark import SpringCube
from .certification import (
    EnclosureCandidate,
    VerificationStatus,
    certify_compliance_sensitivity,
)

__all__ = [
    "SpringCube",
    "EnclosureCandidate",
    "VerificationStatus",
    "certify_compliance_sensitivity",
]

__version__ = "0.1.0"
