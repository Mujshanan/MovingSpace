"""MovingSpace: research tools for moving-space sensitivity analysis."""

from .moving_galerkin import (
    MovingGalerkinProblem,
    certificate_json,
    solve_and_certify,
)

__version__ = "0.1.0.dev0"

__all__ = [
    "__version__",
    "MovingGalerkinProblem",
    "certificate_json",
    "solve_and_certify",
]
