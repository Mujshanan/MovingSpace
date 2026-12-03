"""Run the M3 affine cantilever diagnostic; writes no fabricated results."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from affine_cantilever import (
    affine_cell, assemble_q4, matrices_at, cell_stability_floors,
    frozen_anchor_residual_envelope, newmark_average_acceleration,
    sampled_energy_output_bound
)


def main() -> None:
    ops = assemble_q4(nx=8, ny=2)
    alpha_c = beta_c = 0.0
    radius = 1.0e-3
    cell = affine_cell(alpha_c, beta_c, radius, radius)
    mc, kc = matrices_at((alpha_c, beta_c), ops)
    ix = np.ix_(ops.free_dofs, ops.free_dofs)
    mf, kf = mc[ix], kc[ix]
    dt, nsteps = 5.0e-4, 300
    q, v, acc, _ = newmark_average_acceleration(
        mf, kf, ops.load_free, dt, nsteps
    )
    times = np.arange(nsteps+1)*dt
    floors = cell_stability_floors(alpha_c, beta_c, cell, ops)
    free = ops.free_dofs
    dmass_bound = cell.d_j*np.linalg.norm(ops.mass_ref[ix], 2)
    dstiff_bound = (
        cell.d_cx*np.linalg.norm(ops.kx[ix], 2)
        + cell.d_cy*np.linalg.norm(ops.ky[ix], 2)
    )
    residual = frozen_anchor_residual_envelope(
        alpha_c, beta_c, cell, ops, q, v, acc, times
    )
    sampled_bound = sampled_energy_output_bound(
        times, residual["residual_envelope"],
        floors["m_star"], floors["k_star"]
    )

    # Independent interior-point HF comparisons. These are diagnostics only.
    rng = np.random.default_rng(20261203)
    errors = []
    for _ in range(20):
        theta = (rng.uniform(-radius, radius),
                 rng.uniform(-radius, radius))
        mt, kt = matrices_at(theta, ops)
        qhf, _, _, _ = newmark_average_acceleration(
            mt[ix], kt[ix], ops.load_free, dt, nsteps
        )
        errors.append(float(np.max(np.abs(qhf[ops.tip_dof_free]-q[ops.tip_dof_free]))))

    result = {
        "benchmark": "M3 affine FFD Q4 plane-stress cantilever",
        "status": "diagnostic_only_not_a_continuous_time_certificate",
        "mesh": {"nx": 8, "ny": 2},
        "time": {"dt": dt, "nsteps": nsteps, "final_time": dt*nsteps},
        "cell": {
            "alpha_center": alpha_c, "beta_center": beta_c,
            "alpha_radius": radius, "beta_radius": radius,
            "j_min": cell.j_min, "j_max": cell.j_max,
            "d_j": cell.d_j, "d_cx": cell.d_cx, "d_cy": cell.d_cy
        },
        "operator_variation_bounds": {
            "mass_spectral_norm_bound": float(dmass_bound),
            "stiffness_spectral_norm_bound": float(dstiff_bound)
        },
        "stability_floors": floors,
        "sampled_energy_output_bound_m": sampled_bound,
        "interior_point_output_error_max_m": max(errors),
        "interior_point_output_error_mean_m": float(np.mean(errors)),
        "sampled_bound_to_max_observed_error_ratio": (
            float(sampled_bound/max(errors)) if max(errors) > 0 else None
        ),
        "n_interior_points": len(errors),
        "interpretation": (
            "A positive floor and pointwise operator/residual tests do not prove "
            "a continuous-time whole-cell output enclosure. Inspect bound "
            "conservatism before claiming practical reuse."
        )
    }
    out = Path(__file__).with_name("M3_diagnostic_results.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
