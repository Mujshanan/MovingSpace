"""Public benchmark interface.

The implementation delegates to the repository's preserved reference adapter,
so the original 8-node, 28-member lateral-load benchmark is not redefined.
"""
from __future__ import annotations

from benchmarks.spring_cube_woodbury import SpringCubeWoodburyAdapter


class SpringCube:
    """Original spring-cube benchmark with four variable vertical members.

    This is a numerical model. Floating-point diagnostics are not rigorous
    interval certificates or claims about physical structural safety.
    """

    def __init__(
        self, reference_kappa: float = 1.0, interval_radius: float = 0.1
    ) -> None:
        self._adapter = SpringCubeWoodburyAdapter(
            reference_kappa=reference_kappa,
            interval_radius=interval_radius,
        )

    @property
    def reference_compliance(self) -> float:
        return self._adapter.reference_compliance

    @property
    def reduced_interaction_norm(self) -> float:
        return self._adapter.G_norm

    def solve(self, kappa: float = 1.0):
        """Return a dictionary containing displacement and compliance."""
        q = self._adapter.direct_solution(kappa)
        return {
            "kappa": float(kappa),
            "displacement": q.copy(),
            "compliance": float(self._adapter.force @ q),
            "method": "direct_floating_point",
        }

    def solve_woodbury(self, kappa: float = 1.0):
        """Return the low-rank update result and its direct-solve discrepancy."""
        sample = self._adapter.evaluate(kappa)
        return {
            "kappa": sample.kappa,
            "compliance": sample.woodbury_compliance,
            "direct_compliance": sample.direct_compliance,
            "state_update_error": sample.state_update_error,
            "scalar_formula_error": sample.scalar_formula_error,
            "method": "woodbury_floating_point",
        }

    def sample(self, kappas):
        return self._adapter.sample_interval(tuple(float(k) for k in kappas))

    @property
    def _reference_adapter(self):
        """Internal access for the certification adapter."""
        return self._adapter
