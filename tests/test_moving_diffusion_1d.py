import math

import numpy as np
import pytest

from movingspace.benchmarks.moving_diffusion_1d import (
    exact_state,
    manufactured_forcing,
    pulled_back_coefficient,
    run_pedat_v04a_benchmark,
    solve_p1,
)


def test_manufactured_solution_has_homogeneous_dirichlet_values():
    x = np.array([0.0, 1.0])
    np.testing.assert_allclose(exact_state(x, 0.17), 0.0, atol=1e-14)
    assert np.all(np.isfinite(manufactured_forcing(np.linspace(0.0, 1.0, 31), 0.1)))


def test_pullback_coefficient_derivative_matches_analytic_beta_expression():
    x = np.linspace(0.0, 1.0, 101)
    step = 1e-6
    numerical = (
        pulled_back_coefficient(x, step) - pulled_back_coefficient(x, -step)
    ) / (2.0 * step)
    analytic = (0.2 - np.pi / 4.0) * np.cos(np.pi * x)
    np.testing.assert_allclose(numerical, analytic, rtol=1e-8, atol=1e-9)
    assert math.isclose(np.pi / 4.0 - 0.2, 0.5853981633974483)


@pytest.mark.parametrize("elements", [8, 16, 32])
def test_pedat_components_bound_the_fd_sensitivity_error_diagnostic(elements):
    result = run_pedat_v04a_benchmark(elements=elements)
    assert result.delta_0_energy > 0.0
    assert result.delta_1_energy > 0.0
    assert result.theorem_bound_diagnostic > 0.0
    assert all(
        value <= result.theorem_bound_diagnostic * (1.0 + 2e-8)
        for value in result.sensitivity_error_norms
    )
    assert result.fd_consistency_norms[-1] == 0.0
    assert result.fd_consistency_norms[0] > result.fd_consistency_norms[-1]


def test_finite_difference_steps_must_be_positive_and_unique():
    with pytest.raises(ValueError, match="POSITIVE_FINITE"):
        run_pedat_v04a_benchmark(finite_difference_steps=(1e-3, 0.0))
    with pytest.raises(ValueError, match="MUST_BE_UNIQUE"):
        run_pedat_v04a_benchmark(finite_difference_steps=(1e-3, 1e-3))


def test_p1_solver_rejects_nonpositive_jacobian_parameter():
    with pytest.raises(ValueError, match="ORIENTATION_PRESERVING"):
        solve_p1(8, -2.0)

    with pytest.raises(ValueError, match="STRICTLY_DESCENDING"):
        run_pedat_v04a_benchmark(finite_difference_steps=(1e-3, 2e-3))
