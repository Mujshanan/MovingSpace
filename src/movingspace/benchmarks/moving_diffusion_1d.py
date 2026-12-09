"""P1 finite-element diagnostic for the PEDAT-V04A 1D diffusion example.

The routine reports numerical diagnostics, not a mathematically certified
continuous bound. Quadrature and finite-difference errors are not enclosed.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math

import numpy as np
import numpy.typing as npt


FloatArray = npt.NDArray[np.float64]


@dataclass(frozen=True)
class PEDATBenchmarkResult:
    elements: int
    quadrature_order: int
    beta_analytic_upper_bound: float
    delta_0_energy: float
    delta_1_energy: float
    theorem_bound_diagnostic: float
    finite_difference_steps: tuple[float, ...]
    sensitivity_error_norms: tuple[float, ...]
    fd_consistency_norms: tuple[float, ...]

    def to_dict(self) -> dict:
        return asdict(self)


def _phi(x: FloatArray) -> FloatArray:
    return 0.25 * np.sin(np.pi * x)


def _phi_x(x: FloatArray) -> FloatArray:
    return 0.25 * np.pi * np.cos(np.pi * x)


def _kappa(x: FloatArray, t: float) -> FloatArray:
    mapped = x + t * _phi(x)
    return 1.0 + 0.3 * np.sin(np.pi * mapped) + 0.2 * t * np.cos(np.pi * mapped)


def pulled_back_coefficient(x: FloatArray, t: float) -> FloatArray:
    """C_t = kappa(T_t,t)/(1+t*phi'(x)); T_t is orientation preserving here."""
    jacobian = 1.0 + t * _phi_x(x)
    if np.any(jacobian <= 0.0):
        raise ValueError("MAP_NOT_ORIENTATION_PRESERVING")
    return _kappa(x, t) / jacobian


def exact_state(x: FloatArray, t: float) -> FloatArray:
    mapped = x + t * _phi(x)
    return np.sin(np.pi * mapped) * np.exp(-0.4 * t)


def exact_state_x(x: FloatArray, t: float) -> FloatArray:
    mapped = x + t * _phi(x)
    jacobian = 1.0 + t * _phi_x(x)
    return np.pi * np.cos(np.pi * mapped) * jacobian * np.exp(-0.4 * t)


def exact_sensitivity_x(x: FloatArray) -> FloatArray:
    """Derivative in t at zero of d/dx[sin(pi*T_t) exp(-0.4t)]."""
    return 0.25 * np.pi**2 * np.cos(2.0 * np.pi * x) - 0.4 * np.pi * np.cos(np.pi * x)


def manufactured_forcing(x: FloatArray, t: float) -> FloatArray:
    """Return -(C_t * y_x)' using the exact manufactured flux derivative."""
    mapped = x + t * _phi(x)
    jacobian = 1.0 + t * _phi_x(x)
    kappa = _kappa(x, t)
    kappa_x = (
        0.3 * np.pi * np.cos(np.pi * mapped)
        - 0.2 * t * np.pi * np.sin(np.pi * mapped)
    ) * jacobian
    flux_x = np.exp(-0.4 * t) * (
        kappa_x * np.pi * np.cos(np.pi * mapped)
        - kappa * np.pi**2 * np.sin(np.pi * mapped) * jacobian
    )
    return -flux_x


def _quadrature(order: int) -> tuple[FloatArray, FloatArray]:
    points, weights = np.polynomial.legendre.leggauss(order)
    return points.astype(float), weights.astype(float)


def _assemble(
    elements: int, t: float, quadrature_order: int
) -> tuple[FloatArray, FloatArray]:
    if isinstance(elements, bool) or not isinstance(elements, int) or elements < 2:
        raise ValueError("ELEMENT_COUNT_MUST_BE_INTEGER_AT_LEAST_TWO")
    if isinstance(quadrature_order, bool) or not isinstance(quadrature_order, int):
        raise TypeError("QUADRATURE_ORDER_MUST_BE_INTEGER")
    if quadrature_order < 4:
        raise ValueError("QUADRATURE_ORDER_TOO_LOW")
    nodes = np.linspace(0.0, 1.0, elements + 1)
    stiffness = np.zeros((elements - 1, elements - 1), dtype=float)
    load = np.zeros(elements - 1, dtype=float)
    points, weights = _quadrature(quadrature_order)

    for element in range(elements):
        left, right = nodes[element], nodes[element + 1]
        length = right - left
        x = left + 0.5 * length * (points + 1.0)
        w = 0.5 * length * weights
        gradients = np.array([-1.0 / length, 1.0 / length])
        coefficient = pulled_back_coefficient(x, t)
        local_k = np.outer(gradients, gradients) * np.dot(w, coefficient)
        local_f = np.zeros(2, dtype=float)
        forcing = manufactured_forcing(x, t)
        for q in range(quadrature_order):
            r = (x[q] - left) / length
            shape = np.array([1.0 - r, r])
            local_f += w[q] * forcing[q] * shape

        global_ids = (element - 1, element)
        for i, gi in enumerate(global_ids):
            if not 0 <= gi < elements - 1:
                continue
            load[gi] += local_f[i]
            for j, gj in enumerate(global_ids):
                if 0 <= gj < elements - 1:
                    stiffness[gi, gj] += local_k[i, j]

    return nodes, np.linalg.solve(stiffness, load)


def solve_p1(elements: int, t: float, quadrature_order: int = 24) -> tuple[FloatArray, FloatArray]:
    """Solve the pulled-back Dirichlet problem on a uniform reference mesh."""
    if not math.isfinite(t):
        raise ValueError("PARAMETER_MUST_BE_FINITE")
    if np.min(1.0 + t * _phi_x(np.linspace(0.0, 1.0, 101))) <= 0.0:
        raise ValueError("MAP_NOT_ORIENTATION_PRESERVING")
    nodes, interior = _assemble(elements, t, quadrature_order)
    values = np.zeros(elements + 1, dtype=float)
    values[1:-1] = interior
    return nodes, values


def _projection_of_sensitivity(
    elements: int, quadrature_order: int
) -> tuple[FloatArray, FloatArray]:
    nodes = np.linspace(0.0, 1.0, elements + 1)
    stiffness = np.zeros((elements - 1, elements - 1), dtype=float)
    rhs = np.zeros(elements - 1, dtype=float)
    points, weights = _quadrature(quadrature_order)

    for element in range(elements):
        left, right = nodes[element], nodes[element + 1]
        length = right - left
        x = left + 0.5 * length * (points + 1.0)
        w = 0.5 * length * weights
        gradients = np.array([-1.0 / length, 1.0 / length])
        coefficient = pulled_back_coefficient(x, 0.0)
        local_k = np.outer(gradients, gradients) * np.dot(w, coefficient)
        weighted_sensitivity = coefficient * exact_sensitivity_x(x)
        local_rhs = gradients * np.dot(w, weighted_sensitivity)
        global_ids = (element - 1, element)
        for i, gi in enumerate(global_ids):
            if not 0 <= gi < elements - 1:
                continue
            rhs[gi] += local_rhs[i]
            for j, gj in enumerate(global_ids):
                if 0 <= gj < elements - 1:
                    stiffness[gi, gj] += local_k[i, j]

    projected = np.zeros(elements + 1, dtype=float)
    projected[1:-1] = np.linalg.solve(stiffness, rhs)
    return nodes, projected


def _energy_norm_difference(
    nodes: FloatArray,
    left_values: FloatArray,
    right_derivative,
    quadrature_order: int = 48,
) -> float:
    points, weights = _quadrature(quadrature_order)
    total = 0.0
    for element in range(len(nodes) - 1):
        left, right = nodes[element], nodes[element + 1]
        length = right - left
        x = left + 0.5 * length * (points + 1.0)
        derivative = (left_values[element + 1] - left_values[element]) / length
        difference = derivative - right_derivative(x)
        total += 0.5 * length * np.dot(
            weights, pulled_back_coefficient(x, 0.0) * difference**2
        )
    return math.sqrt(max(total, 0.0))


def _energy_norm_between_p1(
    nodes: FloatArray, first: FloatArray, second: FloatArray
) -> float:
    return _energy_norm_difference(
        nodes, first,
        lambda x: np.zeros_like(x) + np.nan,
    ) if False else _energy_norm_of_p1_difference(nodes, first, second)


def _energy_norm_of_p1_difference(
    nodes: FloatArray, first: FloatArray, second: FloatArray
) -> float:
    points, weights = _quadrature(48)
    total = 0.0
    for element in range(len(nodes) - 1):
        left, right = nodes[element], nodes[element + 1]
        length = right - left
        x = left + 0.5 * length * (points + 1.0)
        first_derivative = (first[element + 1] - first[element]) / length
        second_derivative = (second[element + 1] - second[element]) / length
        total += 0.5 * length * np.dot(
            weights,
            pulled_back_coefficient(x, 0.0)
            * (first_derivative - second_derivative) ** 2,
        )
    return math.sqrt(max(total, 0.0))


def run_pedat_v04a_benchmark(
    elements: int = 16,
    finite_difference_steps: tuple[float, ...] = (1.0e-2, 5.0e-3, 2.5e-3, 1.25e-3),
    quadrature_order: int = 24,
) -> PEDATBenchmarkResult:
    """Evaluate the theorem components and a finite-difference diagnostic sweep."""
    if not finite_difference_steps:
        raise ValueError("FINITE_DIFFERENCE_STEPS_REQUIRED")
    if any(not math.isfinite(step) or step <= 0.0 for step in finite_difference_steps):
        raise ValueError("FINITE_DIFFERENCE_STEPS_MUST_BE_POSITIVE_FINITE")
    if len(set(finite_difference_steps)) != len(finite_difference_steps):
        raise ValueError("FINITE_DIFFERENCE_STEPS_MUST_BE_UNIQUE")

    nodes, discrete_state = solve_p1(elements, 0.0, quadrature_order)
    delta_0 = _energy_norm_difference(
        nodes, discrete_state, lambda x: np.pi * np.cos(np.pi * x)
    )
    projection_nodes, projected_sensitivity = _projection_of_sensitivity(
        elements, quadrature_order
    )
    if not np.array_equal(nodes, projection_nodes):
        raise RuntimeError("REFERENCE_MESH_MISMATCH")
    delta_1 = _energy_norm_difference(
        nodes, projected_sensitivity, exact_sensitivity_x
    )
    beta = np.pi / 4.0 - 0.2
    bound = math.sqrt((beta * delta_0) ** 2 + delta_1**2)

    derivative_approximations = []
    sensitivity_errors = []
    for step in finite_difference_steps:
        _, plus = solve_p1(elements, step, quadrature_order)
        _, minus = solve_p1(elements, -step, quadrature_order)
        derivative = (plus - minus) / (2.0 * step)
        derivative_approximations.append(derivative)
        sensitivity_errors.append(
            _energy_norm_difference(nodes, derivative, exact_sensitivity_x)
        )

    consistency = []
    finest = derivative_approximations[-1]
    for derivative in derivative_approximations:
        consistency.append(_energy_norm_between_p1(nodes, derivative, finest))

    return PEDATBenchmarkResult(
        elements=elements,
        quadrature_order=quadrature_order,
        beta_analytic_upper_bound=beta,
        delta_0_energy=delta_0,
        delta_1_energy=delta_1,
        theorem_bound_diagnostic=bound,
        finite_difference_steps=finite_difference_steps,
        sensitivity_error_norms=tuple(sensitivity_errors),
        fd_consistency_norms=tuple(consistency),
    )
