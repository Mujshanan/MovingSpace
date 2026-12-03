import numpy as np
import pytest

from affine_cantilever import (
    affine_cell, assemble_q4, matrices_at, cell_stability_floors,
    frozen_anchor_residual_envelope, newmark_average_acceleration,
    assemble_q4_direct_stiffness
)


@pytest.fixture(scope="module")
def model():
    ops = assemble_q4(nx=4, ny=2)
    return ops


def test_affine_cell_rejects_inversion():
    with pytest.raises(ValueError):
        affine_cell(0.0, 0.0, 1.01, 0.01)


def test_exact_mass_and_stiffness_decomposition(model):
    theta = (0.013, -0.009)
    a, b = 1+theta[0], 1+theta[1]
    mass, stiff = matrices_at(theta, model)
    assert np.allclose(mass, a*b*model.mass_ref, rtol=1e-13, atol=1e-12)
    expected = (b/a)*model.kx + (a/b)*model.ky + model.kxy
    assert np.allclose(stiff, expected, rtol=1e-13, atol=1e-7)
    assert np.allclose(stiff, stiff.T, rtol=1e-12, atol=1e-6)


def test_cell_matrix_bounds_cover_random_interior_points(model):
    ac, bc, ra, rb = 0.0, 0.0, 0.001, 0.001
    cell = affine_cell(ac, bc, ra, rb)
    mc, kc = matrices_at((ac, bc), model)
    free = model.free_dofs
    ix = np.ix_(free, free)
    dmass = cell.d_j*np.linalg.norm(model.mass_ref[ix], 2)
    dstiff = (
        cell.d_cx*np.linalg.norm(model.kx[ix], 2)
        + cell.d_cy*np.linalg.norm(model.ky[ix], 2)
    )
    rng = np.random.default_rng(20261203)
    for _ in range(30):
        theta = (rng.uniform(-ra, ra), rng.uniform(-rb, rb))
        mt, kt = matrices_at(theta, model)
        assert np.linalg.norm((mt-mc)[ix], 2) <= dmass*(1+1e-10)+1e-10
        assert np.linalg.norm((kt-kc)[ix], 2) <= dstiff*(1+1e-10)+1e-6


def test_relative_stability_floor_is_valid_and_cell_dependent(model):
    cell = affine_cell(0.0, 0.0, 1e-4, 1e-4)
    floors = cell_stability_floors(0.0, 0.0, cell, model)
    assert floors["stability_certified"]
    assert floors["m_star"] > 0
    assert floors["k_star"] > 0


def test_residual_action_envelope_covers_direct_residual_at_time_nodes(model):
    ac, bc, ra, rb = 0.0, 0.0, 0.001, 0.001
    cell = affine_cell(ac, bc, ra, rb)
    mc, kc = matrices_at((ac, bc), model)
    free = model.free_dofs
    ix = np.ix_(free, free)
    mf, kf = mc[ix], kc[ix]
    dt, nsteps = 2.5e-4, 20
    q, v, acc, cmat = newmark_average_acceleration(
        mf, kf, model.load_free, dt, nsteps
    )
    times = np.arange(nsteps+1)*dt
    env = frozen_anchor_residual_envelope(
        ac, bc, cell, model, q, v, acc, times
    )["residual_envelope"]

    rng = np.random.default_rng(42)
    for _ in range(5):
        theta = (rng.uniform(-ra, ra), rng.uniform(-rb, rb))
        mt, kt = matrices_at(theta, model)
        mtf, ktf = mt[ix], kt[ix]
        ctf = 1e-5*ktf
        for i, t in enumerate(times):
            force = model.load_free*np.sin(2*np.pi*8*t)
            residual = force-mtf@acc[:, i]-ctf@v[:, i]-ktf@q[:, i]
            assert np.linalg.norm(residual) <= env[i]*(1+1e-9)+1e-7



def test_decomposition_matches_independent_direct_physical_assembly(model):
    theta = (0.017, -0.011)
    _, k_decomposed = matrices_at(theta, model)
    k_direct = assemble_q4_direct_stiffness(
        theta, nx=4, ny=2
    )
    assert np.allclose(k_decomposed, k_direct, rtol=2e-12, atol=2e-5)
