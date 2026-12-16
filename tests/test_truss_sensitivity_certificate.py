"""Residual-based sensitivity certificate on a moving-space elastic truss.

This is a finite-dimensional reference benchmark.  It verifies the estimator
identity for a fully assembled linear truss and a moving reduced Galerkin
space; it is not a continuum-FEM discretization certificate.
"""

import numpy as np
import numpy.typing as npt


def _truss_data(theta: float) -> tuple[npt.NDArray, ...]:
    """Assemble K, K', and the pulled-back free-DOF problem exactly by formulas."""
    coordinates = np.array(
        [
            [0.0, 0.0],
            [2.0, 0.0],
            [0.45 + 0.12 * theta, 1.10 + 0.04 * theta],
            [2.45 + 0.12 * theta, 1.10 + 0.04 * theta],
        ]
    )
    coordinates_dot = np.array(
        [[0.0, 0.0], [0.0, 0.0], [0.12, 0.04], [0.12, 0.04]]
    )
    members = ((0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2))
    stiffness = np.zeros((8, 8))
    stiffness_dot = np.zeros((8, 8))
    axial_rigidity = 2.0e6

    for start, end in members:
        delta = coordinates[end] - coordinates[start]
        delta_dot = coordinates_dot[end] - coordinates_dot[start]
        length = np.linalg.norm(delta)
        direction = delta / length
        length_dot = direction @ delta_dot
        direction_dot = (delta_dot - direction * length_dot) / length
        direction_outer = np.outer(direction, direction)
        direction_outer_dot = np.outer(direction_dot, direction) + np.outer(
            direction, direction_dot
        )
        block = np.block(
            [
                [direction_outer, -direction_outer],
                [-direction_outer, direction_outer],
            ]
        )
        block_dot = np.block(
            [
                [direction_outer_dot, -direction_outer_dot],
                [-direction_outer_dot, direction_outer_dot],
            ]
        )
        factor = axial_rigidity / length
        factor_dot = -axial_rigidity * length_dot / length**2
        element = factor * block
        element_dot = factor_dot * block + factor * block_dot
        dofs = np.array([2 * start, 2 * start + 1, 2 * end, 2 * end + 1])
        stiffness[np.ix_(dofs, dofs)] += element
        stiffness_dot[np.ix_(dofs, dofs)] += element_dot

    free = np.array([2, 4, 5, 6, 7])
    constrained = np.array([0, 1, 3])
    load = np.zeros(8)
    load[[2, 4, 5, 6, 7]] = [250.0, 400.0, -1200.0, 300.0, -1500.0]
    load_dot = np.zeros(8)

    # Nonzero, parameter-dependent vertical settlement at node 1.
    lift = np.zeros(8)
    lift[3] = 0.001 + 0.002 * theta
    lift_dot = np.zeros(8)
    lift_dot[3] = 0.002

    a = stiffness[np.ix_(free, free)]
    a_dot = stiffness_dot[np.ix_(free, free)]
    k_fc = stiffness[np.ix_(free, constrained)]
    k_fc_dot = stiffness_dot[np.ix_(free, constrained)]
    f = load[free] - k_fc @ lift[constrained]
    f_dot = (
        load_dot[free]
        - k_fc_dot @ lift[constrained]
        - k_fc @ lift_dot[constrained]
    )

    # Rank-four trial space in the five-dimensional free-DOF space.
    basis_0 = np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
            [0.25, -0.15, 0.20, 0.10],
        ]
    )
    basis_dot = np.array(
        [
            [0.0, 0.03, 0.0, 0.0],
            [0.02, 0.0, 0.01, 0.0],
            [0.0, -0.02, 0.0, 0.01],
            [0.01, 0.0, 0.02, 0.0],
            [0.04, -0.03, 0.02, 0.01],
        ]
    )
    basis = basis_0 + theta * basis_dot
    return (
        stiffness,
        stiffness_dot,
        free,
        constrained,
        lift,
        lift_dot,
        a,
        a_dot,
        f,
        f_dot,
        basis,
        basis_dot,
    )


def _reduced_state(theta: float) -> npt.NDArray:
    data = _truss_data(theta)
    a, f, basis = data[6], data[8], data[10]
    reduced = basis.T @ a @ basis
    coefficients = np.linalg.solve(reduced, basis.T @ f)
    return basis @ coefficients


def _discrete_sensitivity(
    theta: float,
    *,
    include_lift_derivative: bool = True,
    include_space_motion: bool = True,
) -> tuple[npt.NDArray, npt.NDArray]:
    data = _truss_data(theta)
    (
        _stiffness,
        _stiffness_dot,
        free,
        _constrained,
        lift,
        lift_dot,
        a,
        a_dot,
        f,
        f_dot,
        basis,
        basis_dot,
    ) = data
    if not include_lift_derivative:
        k_fc = _stiffness[np.ix_(free, _constrained)]
        f_dot = f_dot + k_fc @ lift_dot[_constrained]
    if not include_space_motion:
        basis_dot = np.zeros_like(basis_dot)

    reduced = basis.T @ a @ basis
    coefficients = np.linalg.solve(reduced, basis.T @ f)
    reduced_dot = (
        basis_dot.T @ a @ basis
        + basis.T @ a_dot @ basis
        + basis.T @ a @ basis_dot
    )
    rhs_dot = basis_dot.T @ f + basis.T @ f_dot
    coefficients_dot = np.linalg.solve(
        reduced, rhs_dot - reduced_dot @ coefficients
    )
    free_state = basis @ coefficients
    free_sensitivity = basis_dot @ coefficients + basis @ coefficients_dot

    full_state = lift.copy()
    full_state[free] = free_state
    full_sensitivity = lift_dot.copy()
    full_sensitivity[free] = free_sensitivity
    return full_state, full_sensitivity


def _dual_norm(residual: npt.NDArray, a: npt.NDArray) -> float:
    return float(np.sqrt(residual @ np.linalg.solve(a, residual)))


def _certificate_components(theta: float) -> tuple[float, ...]:
    data = _truss_data(theta)
    (
        _stiffness,
        _stiffness_dot,
        free,
        _constrained,
        _lift,
        _lift_dot,
        a,
        a_dot,
        f,
        f_dot,
        _basis,
        basis_dot,
    ) = data
    full_state, full_sensitivity = _discrete_sensitivity(theta)
    x_h = full_state[free]
    x_h_dot = full_sensitivity[free]

    x = np.linalg.solve(a, f)
    x_dot = np.linalg.solve(a, f_dot - a_dot @ x)
    primal_residual = f - a @ x_h
    sensitivity_residual = f_dot - a_dot @ x_h - a @ x_h_dot

    eigenvalues, eigenvectors = np.linalg.eigh(a)
    assert np.min(eigenvalues) > 0.0
    whitened_derivative = (
        eigenvectors.T @ a_dot @ eigenvectors
    ) / np.sqrt(eigenvalues[:, None] * eigenvalues[None, :])
    derivative_operator_bound = float(np.linalg.norm(whitened_derivative, ord=2))

    primal_bound = _dual_norm(primal_residual, a)
    sensitivity_bound = (
        _dual_norm(sensitivity_residual, a)
        + derivative_operator_bound * primal_bound
    )
    primal_error = float(np.sqrt((x_h - x) @ a @ (x_h - x)))
    sensitivity_error = float(
        np.sqrt((x_h_dot - x_dot) @ a @ (x_h_dot - x_dot))
    )
    return (
        primal_bound,
        sensitivity_bound,
        primal_error,
        sensitivity_error,
        derivative_operator_bound,
        _dual_norm(sensitivity_residual, a),
        float(np.linalg.norm(basis_dot)),
    )


def test_truss_analytic_stiffness_and_load_derivatives_match_differences() -> None:
    theta = 0.23
    data = _truss_data(theta)
    stiffness_dot, load_dot = data[1], data[9]
    errors = []
    for step in (1.0e-3, 3.0e-4, 1.0e-4):
        plus = _truss_data(theta + step)
        minus = _truss_data(theta - step)
        stiffness_fd = (plus[0] - minus[0]) / (2.0 * step)
        load_fd = (plus[8] - minus[8]) / (2.0 * step)
        errors.append(
            np.linalg.norm(stiffness_fd - stiffness_dot)
            + np.linalg.norm(load_fd - load_dot)
        )
    assert errors[0] > errors[1] > errors[2]
    assert errors[2] < 2.0e-4


def test_truss_moving_galerkin_sensitivity_matches_full_displacement_difference() -> None:
    theta = 0.23
    _, analytic = _discrete_sensitivity(theta)
    errors = []
    for step in (3.0e-4, 1.0e-4, 3.0e-5):
        finite_difference = (
            _discrete_sensitivity(theta + step)[0]
            - _discrete_sensitivity(theta - step)[0]
        ) / (2.0 * step)
        errors.append(np.linalg.norm(finite_difference - analytic))
    assert errors[0] > errors[1] > errors[2]
    assert errors[2] < 1.0e-8


def test_truss_residual_estimator_bounds_primal_and_sensitivity_errors() -> None:
    (
        primal_bound,
        sensitivity_bound,
        primal_error,
        sensitivity_error,
        operator_bound,
        residual_bound,
        basis_speed,
    ) = _certificate_components(0.23)
    assert primal_error > 0.0
    assert sensitivity_error > 0.0
    assert operator_bound > 0.0
    assert residual_bound > 0.0
    assert basis_speed > 0.0
    # In exact arithmetic the primal residual norm equals the energy error.
    np.testing.assert_allclose(primal_bound, primal_error, rtol=1.0e-10, atol=1.0e-12)
    # The sensitivity estimate is a rigorous algebraic upper bound.
    assert sensitivity_bound >= sensitivity_error - 1.0e-10


def test_truss_lift_and_trial_space_derivatives_are_both_necessary() -> None:
    theta = 0.23
    _, correct = _discrete_sensitivity(theta)
    _, missing_lift = _discrete_sensitivity(theta, include_lift_derivative=False)
    _, fixed_space_proxy = _discrete_sensitivity(theta, include_space_motion=False)
    assert np.linalg.norm(correct - missing_lift) > 1.0e-3
    assert np.linalg.norm(correct - fixed_space_proxy) > 1.0e-7


def test_exact_rational_certificate_bounds_frozen_binary_truss_problem() -> None:
    from fractions import Fraction

    from movingspace.validated_residual import (
        _inverse,
        _matrix,
        _matvec,
        _vector,
        certify_sensitivity_residual,
    )

    theta = 0.23
    data = _truss_data(theta)
    a, a_dot, f, f_dot = data[6], data[7], data[8], data[9]
    full_state, full_sensitivity = _discrete_sensitivity(theta)
    free = data[2]
    x_h = full_state[free]
    x_h_dot = full_sensitivity[free]

    certificate = certify_sensitivity_residual(
        a, a_dot, f, f_dot, x_h, x_h_dot
    )
    exact_a = _matrix(a)
    exact_a_dot = _matrix(a_dot)
    exact_f = _vector(f)
    exact_f_dot = _vector(f_dot)
    exact_x_h = _vector(x_h)
    exact_x_h_dot = _vector(x_h_dot)
    exact_inverse = _inverse(exact_a)
    exact_x = _matvec(exact_inverse, exact_f)
    exact_x_dot = _matvec(
        exact_inverse,
        [
            rhs - derivative
            for rhs, derivative in zip(
                exact_f_dot, _matvec(exact_a_dot, exact_x), strict=True
            )
        ],
    )
    exact_error_dot = [
        approximate - exact
        for approximate, exact in zip(
            exact_x_h_dot, exact_x_dot, strict=True
        )
    ]
    exact_error_energy_squared = sum(
        (
            exact_error_dot[i] * exact_a[i][j] * exact_error_dot[j]
            for i in range(len(exact_error_dot))
            for j in range(len(exact_error_dot))
        ),
        Fraction(),
    )
    assert exact_error_energy_squared >= 0
    assert certificate["sensitivity_bound"] ** 2 >= exact_error_energy_squared
    assert certificate["operator_factor_upper"] > 0
