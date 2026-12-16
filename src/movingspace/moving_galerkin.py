"""Deterministic finite-dimensional moving-Galerkin reference producer.

This module produces algebraic/reference evidence only. It is not a rigorous
continuum PDE estimator or an engineering-safety certificate.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


@dataclass(frozen=True)
class MovingGalerkinProblem:
    theta: float
    a: Array
    a_dot: Array
    f: Array
    f_dot: Array
    g: Array
    g_dot: Array
    v: Array
    v_dot: Array
    problem_id: str = "moving_galerkin_reference"

    def validate(self) -> None:
        arrays = {
            "a": (self.a, (None, None)),
            "a_dot": (self.a_dot, self.a.shape),
            "f": (self.f, (self.a.shape[0],)),
            "f_dot": (self.f_dot, self.f.shape),
            "g": (self.g, self.f.shape),
            "g_dot": (self.g_dot, self.f.shape),
            "v": (self.v, (self.a.shape[0], None)),
            "v_dot": (self.v_dot, self.v.shape),
        }
        if self.a.ndim != 2 or self.a.shape[0] != self.a.shape[1]:
            raise ValueError("a must be a square matrix")
        for name, (value, expected) in arrays.items():
            if value.ndim != len(expected):
                raise ValueError(f"{name} has an invalid rank")
            for actual, wanted in zip(value.shape, expected):
                if wanted is not None and actual != wanted:
                    raise ValueError(f"{name} has an invalid shape")
            if not np.all(np.isfinite(value)):
                raise ValueError(f"{name} contains non-finite values")
        if self.v.shape[1] == 0:
            raise ValueError("trial space must have positive dimension")
        if not np.isfinite(self.theta):
            raise ValueError("theta must be finite")
        if not self.problem_id.strip():
            raise ValueError("problem_id must be non-empty")


def _canonical_array(value: Array) -> list[Any]:
    return np.asarray(value, dtype=np.float64).tolist()


def _problem_payload(problem: MovingGalerkinProblem) -> dict[str, Any]:
    return {
        "problem_id": problem.problem_id,
        "theta": float(problem.theta),
        "a": _canonical_array(problem.a),
        "a_dot": _canonical_array(problem.a_dot),
        "f": _canonical_array(problem.f),
        "f_dot": _canonical_array(problem.f_dot),
        "g": _canonical_array(problem.g),
        "g_dot": _canonical_array(problem.g_dot),
        "v": _canonical_array(problem.v),
        "v_dot": _canonical_array(problem.v_dot),
    }


def _digest(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _state_at(problem: MovingGalerkinProblem, offset: float) -> Array:
    a = problem.a + offset * problem.a_dot
    f = problem.f + offset * problem.f_dot
    g = problem.g + offset * problem.g_dot
    v = problem.v + offset * problem.v_dot
    k = v.T @ a @ v
    rhs = v.T @ (f - a @ g)
    q = np.linalg.solve(k, rhs)
    return g + v @ q


def solve_and_certify(
    problem: MovingGalerkinProblem,
    *,
    finite_difference_steps: tuple[float, ...] = (3.0e-3, 1.0e-3, 3.0e-4),
    residual_tolerance: float = 1.0e-10,
) -> dict[str, Any]:
    """Solve state/sensitivity and emit a deterministic reference certificate."""
    problem.validate()
    if not finite_difference_steps or any(
        not np.isfinite(h) or h <= 0 for h in finite_difference_steps
    ):
        raise ValueError("finite_difference_steps must contain positive finite steps")
    if not np.isfinite(residual_tolerance) or residual_tolerance <= 0:
        raise ValueError("residual_tolerance must be positive and finite")

    a, ad = problem.a, problem.a_dot
    f, fd = problem.f, problem.f_dot
    g, gd = problem.g, problem.g_dot
    v, vd = problem.v, problem.v_dot
    k = v.T @ a @ v
    k_dot = vd.T @ a @ v + v.T @ ad @ v + v.T @ a @ vd
    rhs = v.T @ (f - a @ g)
    rhs_dot = vd.T @ (f - a @ g) + v.T @ (fd - ad @ g - a @ gd)

    q = np.linalg.solve(k, rhs)
    q_dot = np.linalg.solve(k, rhs_dot - k_dot @ q)
    state = g + v @ q
    sensitivity = gd + vd @ q + v @ q_dot

    state_residual = k @ q - rhs
    sensitivity_residual = k @ q_dot + k_dot @ q - rhs_dot
    fd_rows = []
    for step in finite_difference_steps:
        fd_value = (_state_at(problem, step) - _state_at(problem, -step)) / (2.0 * step)
        fd_rows.append({
            "step": float(step),
            "sensitivity_error_norm": float(np.linalg.norm(fd_value - sensitivity)),
        })

    # A time-dependent invertible change of coordinates in the trial basis.
    generator = np.array([[0.2, 0.1], [-0.05, 0.15]], dtype=np.float64)
    if v.shape[1] != 2:
        gauge_error = None
        gauge_status = "NOT_APPLICABLE"
    else:
        identity = np.eye(2)
        transform = identity  # gauge evaluated at the reference parameter
        transformed_v = v @ transform
        transformed_v_dot = vd @ transform + v @ generator
        transformed_problem = MovingGalerkinProblem(
            theta=problem.theta, a=a, a_dot=ad, f=f, f_dot=fd, g=g, g_dot=gd,
            v=transformed_v, v_dot=transformed_v_dot, problem_id=problem.problem_id,
        )
        transformed = _solve_without_diagnostics(transformed_problem)
        gauge_error = float(np.linalg.norm(transformed - sensitivity))
        gauge_status = "PASS" if gauge_error <= max(residual_tolerance, 1.0e-10) else "FAIL"

    input_hash = _digest(_problem_payload(problem))
    evidence = {
        "state_reduced_residual_norm": float(np.linalg.norm(state_residual)),
        "sensitivity_reduced_residual_norm": float(np.linalg.norm(sensitivity_residual)),
        "finite_difference_sweep": fd_rows,
        "basis_gauge_invariance": {
            "status": gauge_status,
            "sensitivity_difference_norm": gauge_error,
        },
    }
    return {
        "certificate_type": "moving_galerkin_directional_sensitivity",
        "certificate_version": "0.1.0",
        "problem_id": problem.problem_id,
        "scope": {
            "parameter": float(problem.theta),
            "direction": 1.0,
            "ambient_dimension": int(a.shape[0]),
            "trial_dimension": int(v.shape[1]),
        },
        "candidate": {
            "state": _canonical_array(state),
            "sensitivity": _canonical_array(sensitivity),
            "reduced_coordinates": _canonical_array(q),
            "reduced_sensitivity": _canonical_array(q_dot),
        },
        "evidence": evidence,
        "tolerances": {"reduced_residual": float(residual_tolerance)},
        "provenance": {
            "input_sha256": input_hash,
            "producer": "movingspace.moving_galerkin",
            "numpy_version": np.__version__,
        },
        "disposition": "REFERENCE_CASE_ONLY",
        "limitations": [
            "finite-dimensional manufactured reference case only",
            "not a PEDAT-V04A estimator certificate",
            "not a continuum PDE or engineering-safety certificate",
            "producer evidence requires independent verification before CAL admission",
        ],
    }


def _solve_without_diagnostics(problem: MovingGalerkinProblem) -> Array:
    problem.validate()
    k = problem.v.T @ problem.a @ problem.v
    k_dot = (
        problem.v_dot.T @ problem.a @ problem.v
        + problem.v.T @ problem.a_dot @ problem.v
        + problem.v.T @ problem.a @ problem.v_dot
    )
    rhs = problem.v.T @ (problem.f - problem.a @ problem.g)
    rhs_dot = (
        problem.v_dot.T @ (problem.f - problem.a @ problem.g)
        + problem.v.T @ (
            problem.f_dot - problem.a_dot @ problem.g - problem.a @ problem.g_dot
        )
    )
    q = np.linalg.solve(k, rhs)
    q_dot = np.linalg.solve(k, rhs_dot - k_dot @ q)
    return problem.g_dot + problem.v_dot @ q + problem.v @ q_dot


def certificate_json(certificate: dict[str, Any]) -> str:
    """Serialize a certificate deterministically for storage or transport."""
    return json.dumps(certificate, sort_keys=True, separators=(",", ":"), allow_nan=False)
