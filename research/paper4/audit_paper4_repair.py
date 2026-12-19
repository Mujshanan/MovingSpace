"""Reproducibility audit for Paper 4's supplied repair examples.

Run:
    python audit_paper4_repair.py

Dependencies:
    numpy
    scipy

This script intentionally preserves the optimization models in the supplied
draft. It audits their outputs; it does not tune them to match manuscript
claims. The results are synthetic toy-model diagnostics, not structural
engineering validation.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize


def highrise_drift(s: np.ndarray) -> float:
    return float(1.0 / (0.6 * np.min(s) + 0.4 * np.mean(s) + 1e-9))


def solve_highrise(s0: np.ndarray):
    mean0 = float(s0.mean())

    def objective(s):
        return highrise_drift(s) + 0.02 * np.sum((s - s0) ** 2)

    result = minimize(
        objective,
        s0.copy(),
        method="SLSQP",
        bounds=[(0.3, 1.5)] * len(s0),
        constraints=[{"type": "eq", "fun": lambda s: s.mean() - mean0}],
        options={"ftol": 1e-12, "maxiter": 2000},
    )
    return result, highrise_drift(result.x)


def solve_column(s0: np.ndarray, extra: float = 0.20):
    target = float(s0.mean() * (1.0 + extra))

    def objective(s):
        return highrise_drift(s) + 0.02 * np.sum((s - s0) ** 2)

    result = minimize(
        objective,
        s0.copy(),
        method="SLSQP",
        bounds=[(0.3, 1.5)] * len(s0),
        constraints=[{"type": "ineq", "fun": lambda s: target - s.mean()}],
        options={"ftol": 1e-12, "maxiter": 2000},
    )
    return result, highrise_drift(result.x)


C = 5e12
M = 3.0
CYCLES = 1e6


def fatigue_damage(stress: np.ndarray) -> float:
    # Maximum member Miner damage, exactly as in the supplied draft.
    return float(np.max(CYCLES * stress**M / C))


def solve_fatigue(stress0: np.ndarray):
    total = float(stress0.sum())
    result = minimize(
        lambda stress: fatigue_damage(stress),
        stress0.copy(),
        method="SLSQP",
        bounds=[(50.0, 200.0)] * len(stress0),
        constraints=[{"type": "eq", "fun": lambda stress: stress.sum() - total}],
        options={"ftol": 1e-12, "maxiter": 2000},
    )

    # Preserve the supplied conditional local-strengthening step verbatim.
    stress_after = result.x.copy()
    local_strengthening_applied = fatigue_damage(stress_after) >= 1.0
    if local_strengthening_applied:
        idx = int(np.argmax(stress_after))
        stress_after[idx] *= 0.7

    return result, stress_after, local_strengthening_applied


def main():
    np.set_printoptions(precision=8, suppress=True)

    # High-rise example from the supplied draft.
    s_hr = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5])
    hr_result, hr_after = solve_highrise(s_hr)
    print("HIGH-RISE")
    print(f"  initial drift: {highrise_drift(s_hr):.6f}")
    print(f"  optimizer success: {hr_result.success}")
    print(f"  final drift: {hr_after:.6f}")
    print(f"  final allocation: {hr_result.x}")
    print(f"  conserved mean: {s_hr.mean():.6f} -> {hr_result.x.mean():.6f}")

    # Single-column tapered example from the supplied draft.
    s_col = 1.0 - 0.5 * np.linspace(0.0, 1.0, 20)
    print("\nSINGLE COLUMN")
    print(f"  initial drift: {highrise_drift(s_col):.6f}")
    for extra in (0.0, 0.10, 0.20):
        result, final = solve_column(s_col, extra)
        print(
            f"  allowance={extra:.0%}: success={result.success}, "
            f"mean={result.x.mean():.6f}, final drift={final:.6f}"
        )

    # Frame fatigue example from the supplied draft.
    stress0 = np.full(10, 100.0)
    stress0[4] = 180.0
    fatigue_result, stress_after, strengthened = solve_fatigue(stress0)
    print("\nFRAME FATIGUE")
    print(f"  initial max damage: {fatigue_damage(stress0):.6f}")
    print(f"  redistribution optimizer success: {fatigue_result.success}")
    print(f"  damage after redistribution: {fatigue_damage(fatigue_result.x):.6f}")
    print(f"  local strengthening branch executed: {strengthened}")
    print(f"  damage returned by supplied function: {fatigue_damage(stress_after):.6f}")
    print(f"  redistributed stresses: {fatigue_result.x}")

    # Guard against silently changing the audited model's qualitative result.
    assert hr_result.success
    assert abs(highrise_drift(s_hr) - 1.6666666667) < 1e-5
    assert abs(hr_after - 1.3334) < 2e-3
    col20, col20_drift = solve_column(s_col, 0.20)
    assert col20.success
    assert 1.10 < col20_drift < 1.13
    assert fatigue_result.success
    assert fatigue_damage(fatigue_result.x) < 1.0
    assert not strengthened


if __name__ == "__main__":
    main()
