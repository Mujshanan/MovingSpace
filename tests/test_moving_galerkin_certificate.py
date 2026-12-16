"""Independent tests for the public moving-Galerkin certificate producer."""
import numpy as np
import pytest

from movingspace.moving_galerkin import (
    MovingGalerkinProblem,
    certificate_json,
    solve_and_certify,
)


def make_problem() -> MovingGalerkinProblem:
    a = np.array([
        [4.0, 0.3, 0.1, 0.0],
        [0.3, 3.5, 0.2, 0.1],
        [0.1, 0.2, 3.0, 0.25],
        [0.0, 0.1, 0.25, 2.8],
    ])
    a_dot = np.array([
        [0.2, 0.05, 0.0, 0.0],
        [0.05, -0.1, 0.03, 0.0],
        [0.0, 0.03, 0.15, 0.02],
        [0.0, 0.0, 0.02, -0.05],
    ])
    return MovingGalerkinProblem(
        theta=0.23,
        a=a,
        a_dot=a_dot,
        f=np.array([1.0, -0.5, 2.0, 0.7]),
        f_dot=np.array([0.3, 0.2, -0.4, 0.1]),
        g=np.array([0.1, 0.0, -0.1, 0.05]),
        g_dot=np.array([0.2, -0.1, 0.05, 0.08]),
        v=np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.2], [0.1, 0.6]]),
        v_dot=np.array([[0.05, 0.1], [-0.08, 0.03], [0.1, -0.04], [0.02, 0.07]]),
        problem_id="manufactured_affine_galerkin_4x2",
    )


def independent_state(problem: MovingGalerkinProblem, step: float) -> np.ndarray:
    a = problem.a + step * problem.a_dot
    f = problem.f + step * problem.f_dot
    g = problem.g + step * problem.g_dot
    v = problem.v + step * problem.v_dot
    # Independent assembly of the reduced state equation.
    gram = np.einsum("ki,kl,lj->ij", v, a, v)
    load = v.T @ (f - a @ g)
    return g + v @ np.linalg.solve(gram, load)


def independent_sensitivity(problem: MovingGalerkinProblem) -> np.ndarray:
    a, ad, f, fd = problem.a, problem.a_dot, problem.f, problem.f_dot
    g, gd, v, vd = problem.g, problem.g_dot, problem.v, problem.v_dot
    gram = v.T @ a @ v
    gram_dot = vd.T @ a @ v + v.T @ ad @ v + v.T @ a @ vd
    load = v.T @ (f - a @ g)
    load_dot = vd.T @ (f - a @ g) + v.T @ (fd - ad @ g - a @ gd)
    q = np.linalg.solve(gram, load)
    q_dot = np.linalg.solve(gram, load_dot - gram_dot @ q)
    return gd + vd @ q + v @ q_dot


def test_producer_matches_independent_reference_and_finite_difference():
    problem = make_problem()
    cert = solve_and_certify(problem)
    expected = independent_sensitivity(problem)
    actual = np.asarray(cert["candidate"]["sensitivity"])
    np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12)

    errors = [row["sensitivity_error_norm"] for row in cert["evidence"]["finite_difference_sweep"]]
    assert errors[-1] < errors[0]
    assert cert["evidence"]["state_reduced_residual_norm"] < 1e-10
    assert cert["evidence"]["sensitivity_reduced_residual_norm"] < 1e-10


def test_finite_difference_reference_is_independent_of_producer():
    problem = make_problem()
    h = 1e-4
    fd = (independent_state(problem, h) - independent_state(problem, -h)) / (2 * h)
    exact = independent_sensitivity(problem)
    assert np.linalg.norm(fd - exact) < 1e-8


def test_basis_gauge_invariance_is_checked():
    cert = solve_and_certify(make_problem())
    gauge = cert["evidence"]["basis_gauge_invariance"]
    assert gauge["status"] == "PASS"
    assert gauge["sensitivity_difference_norm"] < 1e-10


def test_certificate_serialization_is_deterministic():
    problem = make_problem()
    assert certificate_json(solve_and_certify(problem)) == certificate_json(solve_and_certify(problem))


def test_non_finite_input_is_rejected():
    problem = make_problem()
    problem.a[0, 0] = np.nan
    with pytest.raises(ValueError, match="non-finite"):
        solve_and_certify(problem)


def test_singular_reduced_operator_is_rejected_by_solver():
    problem = make_problem()
    problem.v[:, 1] = problem.v[:, 0]
    with pytest.raises(np.linalg.LinAlgError):
        solve_and_certify(problem)


def test_bad_finite_difference_step_is_rejected():
    with pytest.raises(ValueError, match="positive finite"):
        solve_and_certify(make_problem(), finite_difference_steps=(1e-3, 0.0))


def test_missing_trial_space_motion_changes_sensitivity():
    problem = make_problem()
    correct = independent_sensitivity(problem)
    fixed_space = MovingGalerkinProblem(
        **{
            **problem.__dict__,
            "v_dot": np.zeros_like(problem.v_dot),
        }
    )
    assert np.linalg.norm(correct - independent_sensitivity(fixed_space)) > 1e-2


def test_missing_lift_derivative_changes_sensitivity():
    problem = make_problem()
    correct = independent_sensitivity(problem)
    missing_lift = MovingGalerkinProblem(
        **{**problem.__dict__, "g_dot": np.zeros_like(problem.g_dot)}
    )
    assert np.linalg.norm(correct - independent_sensitivity(missing_lift)) > 1e-2
