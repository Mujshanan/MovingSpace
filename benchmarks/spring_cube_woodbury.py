"""Four-member Woodbury adapter for the original lateral-load spring cube.

This is a floating-point numerical adapter. Its norm/eigenvalue outputs are
diagnostics and must not be treated as rigorous interval certificates.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class WoodburySample:
    kappa: float
    direct_compliance: float
    woodbury_compliance: float
    state_update_error: float
    scalar_formula_error: float
    contraction_number: float
    point_bound: float | None
    point_bound_contains: bool | None


@dataclass(frozen=True)
class LocalEnclosureCandidate:
    reference_compliance: float
    radius: float | None
    lower: float | None
    upper: float | None
    contraction_number: float
    coercivity_lower_bound: float
    conditions_pass: bool
    status: str = "numerical_candidate_only"


class SpringCubeWoodburyAdapter:
    """Rank-four update adapter for the 8-node, 28-member lateral-load cube."""

    def __init__(self, reference_kappa: float = 1.0,
                 interval_radius: float = 0.1) -> None:
        if not np.isfinite(reference_kappa) or not np.isfinite(interval_radius):
            raise ValueError("reference_kappa and interval_radius must be finite")
        if interval_radius <= 0:
            raise ValueError("interval_radius must be positive")

        self.reference_kappa = float(reference_kappa)
        self.interval_radius = float(interval_radius)
        self.coords = np.array(
            [[x, y, z] for z in (0.0, 1.0)
             for y in (0.0, 1.0) for x in (0.0, 1.0)],
            dtype=float,
        )
        self.members = [(i, j) for i in range(8) for j in range(i + 1, 8)]
        self.vertical_members = {(0, 4), (1, 5), (2, 6), (3, 7)}
        self.free_dofs = np.array(
            [3 * node + dof for node in range(4, 8) for dof in range(3)],
            dtype=int,
        )

        K0_full = np.zeros((24, 24))
        K1_full = np.zeros((24, 24))
        for i, j in self.members:
            direction = self.coords[j] - self.coords[i]
            length = float(np.linalg.norm(direction))
            nvec = direction / length
            b = np.zeros(24)
            b[3*i:3*i+3] = -nvec
            b[3*j:3*j+3] = nvec
            contribution = np.outer(b, b) / length
            target = K1_full if (i, j) in self.vertical_members else K0_full
            target += contribution

        self.K0 = K0_full[np.ix_(self.free_dofs, self.free_dofs)]
        self.K1 = K1_full[np.ix_(self.free_dofs, self.free_dofs)]

        self.force = np.zeros(12)
        self.force[0::3] = 1.0  # unit lateral x-load at each top node

        self.U = np.zeros((12, 4))
        for j in range(4):
            self.U[3*j + 2, j] = 1.0

        self.rank_update_assembly_error = float(
            np.linalg.norm(self.K1 - self.U @ self.U.T)
        )
        self.Kc = self.K0 + self.reference_kappa * self.K1
        self.mu_c = float(np.linalg.eigvalsh(self.Kc)[0])
        if self.mu_c <= 0:
            raise ValueError("reference supported stiffness is not positive definite")

        self.qc = np.linalg.solve(self.Kc, self.force)
        self.W = np.linalg.solve(self.Kc, self.U)
        # Compliance Q=f^T q; its adjoint solve is also Kc^{-1}f.
        self.adjoint = np.linalg.solve(self.Kc, self.force)
        self.G = self.U.T @ self.W
        self.z = self.U.T @ self.qc
        self.p = self.U.T @ self.adjoint

        self.G_norm = float(np.linalg.norm(self.G, 2))
        self.p_norm = float(np.linalg.norm(self.p))
        self.z_norm = float(np.linalg.norm(self.z))
        self.U_norm = float(np.linalg.norm(self.U, 2))
        self.reference_compliance = float(self.force @ self.qc)

    def direct_solution(self, kappa: float) -> np.ndarray:
        return np.linalg.solve(self.K0 + float(kappa) * self.K1, self.force)

    def woodbury_solution(self, kappa: float) -> np.ndarray:
        h = float(kappa) - self.reference_kappa
        small_matrix = np.eye(4) + h * self.G
        return self.qc - self.W @ np.linalg.solve(small_matrix, h * self.z)

    def evaluate(self, kappa: float) -> WoodburySample:
        h = float(kappa) - self.reference_kappa
        q_direct = self.direct_solution(kappa)
        q_woodbury = self.woodbury_solution(kappa)
        Q_direct = float(self.force @ q_direct)
        Q_woodbury = float(self.force @ q_woodbury)
        small_matrix = np.eye(4) + h * self.G
        delta_formula = float(
            -h * (self.p @ np.linalg.solve(small_matrix, self.z))
        )
        contraction = abs(h) * self.G_norm
        if contraction < 1.0:
            bound = (
                self.p_norm * abs(h) * self.z_norm / (1.0 - contraction)
            )
            contains = abs(Q_direct - self.reference_compliance) <= bound * (1 + 1e-10)
        else:
            bound, contains = None, None
        return WoodburySample(
            kappa=float(kappa),
            direct_compliance=Q_direct,
            woodbury_compliance=Q_woodbury,
            state_update_error=float(np.linalg.norm(q_direct - q_woodbury)),
            scalar_formula_error=abs(
                (Q_direct - self.reference_compliance) - delta_formula
            ),
            contraction_number=contraction,
            point_bound=bound,
            point_bound_contains=contains,
        )

    def local_enclosure_candidate(self) -> LocalEnclosureCandidate:
        contraction = self.interval_radius * self.G_norm
        coercivity_lower = (
            self.mu_c - self.interval_radius * (self.U_norm ** 2)
        )
        conditions_pass = contraction < 1.0 and coercivity_lower > 0.0
        if conditions_pass:
            radius = (
                self.p_norm * self.interval_radius * self.z_norm
                / (1.0 - contraction)
            )
            lower = self.reference_compliance - radius
            upper = self.reference_compliance + radius
        else:
            radius = lower = upper = None
        return LocalEnclosureCandidate(
            reference_compliance=self.reference_compliance,
            radius=radius,
            lower=lower,
            upper=upper,
            contraction_number=contraction,
            coercivity_lower_bound=coercivity_lower,
            conditions_pass=conditions_pass,
        )

    def sample_interval(self, kappas: tuple[float, ...]) -> tuple[WoodburySample, ...]:
        return tuple(self.evaluate(k) for k in kappas)
