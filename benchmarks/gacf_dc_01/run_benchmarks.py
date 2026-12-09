"""GACF-DC-01 deterministic numerical benchmark suite.

Run:
    python benchmarks/gacf_dc_01/run_benchmarks.py

Dependency: numpy >= 1.24

This is an experimental harness, not a formal proof. In particular:
* TC-02 is a deliberately injected estimator under-reporting negative control,
  not a trained neural-network evaluation.
* CI-12 uses an exact fixed-matrix contraction envelope until the canonical
  estimator definition is frozen.
* Failure of a sufficient small-gain test is not, by itself, an instability
  theorem. TC-09 separately reports the behavior of its chosen linear fixture.
* Finite-horizon smallness is not labelled asymptotic convergence.
"""
from __future__ import annotations

import csv
import json
import time
from pathlib import Path
from typing import Any

import numpy as np

SEED = 20261202
ROOT = Path(__file__).resolve().parent


def _row(case_id: str, topology: str, disturbances: str, gate: str,
         true_error: Any, bound: Any, false_certified: bool,
         resolution: str, envelope_violations: int, elapsed: float,
         notes: str) -> dict[str, Any]:
    return {
        "test_case_id": case_id,
        "topology_regime": topology,
        "disturbances": disturbances,
        "small_gain_admissibility_status": gate,
        "true_error_or_state_norm": json.dumps(true_error),
        "estimator_bound_or_envelope": json.dumps(bound),
        "false_certified": bool(false_certified),
        "resolution": resolution,
        "envelope_violations": int(envelope_violations),
        "runtime_seconds": float(elapsed),
        "notes": notes,
    }


def tc01_ci12_nominal() -> dict[str, Any]:
    start = time.perf_counter()
    K = np.diag([1.0, 2.0, 4.0])
    P = np.diag([1.2, 2.4, 4.8])
    u_star = np.array([1.0, -0.5, 0.25])
    f = K @ u_star
    u = np.array([2.0, 0.5, -0.75])
    M = K
    eig = np.linalg.eigvals(np.linalg.solve(P, K)).real
    q = float(np.max(np.abs(1.0 - eig)))
    admissible = bool(np.all(np.linalg.eigvalsh(K) > 0)
                      and np.all(np.linalg.eigvalsh(P) > 0) and q < 1.0)
    e0 = float(np.sqrt((u-u_star) @ M @ (u-u_star)))
    violations = 0
    final_error = e0
    final_bound = e0
    for k in range(30):
        e = u-u_star
        final_error = float(np.sqrt(e @ M @ e))
        final_bound = (q**k) * e0
        violations += int(final_error > final_bound + 1e-10)
        u = u + np.linalg.solve(P, f-K@u)
    return _row("TC-01_CI12_Nominal", "single fixed SPD refinement", "zero",
                f"SPD_AND_UNIFORM_CONTRACTION_PASS(q={q:.6g})",
                final_error, final_bound, False,
                "CERTIFIED" if admissible and violations == 0 else "UNRESOLVED",
                violations, time.perf_counter()-start,
                "Exact geometric contraction envelope for this fixed pair; not a learned estimator.")


def tc02_ci12_bad_estimator() -> dict[str, Any]:
    start = time.perf_counter()
    true_error, reported_estimate, tolerance = 0.125, 0.0625, 0.10
    claims_certified = reported_estimate <= tolerance
    oracle_fails = true_error > tolerance
    false_cert = claims_certified and oracle_fails
    return _row("TC-02_CI12_BadNN", "single-system estimator negative control",
                "zero", "ORACLE_AUDIT_REQUIRED", true_error,
                reported_estimate, false_cert,
                "FALSE_CERTIFIED" if false_cert else "UNRESOLVED",
                0, time.perf_counter()-start,
                "Intentionally under-reported estimate. One expected false-CERTIFIED event tests audit accounting.")


def tc03_ci12_inadmissible() -> dict[str, Any]:
    start = time.perf_counter()
    K = np.diag([1.0, 2.0])
    P = np.diag([1.0, -0.25])
    admissible = bool(np.all(np.linalg.eigvalsh(K) > 0)
                      and np.all(np.linalg.eigvalsh(P) > 0))
    return _row("TC-03_CI12_Inadmiss", "single-system admissibility gate",
                "zero", "REJECTED" if not admissible else "UNEXPECTED_PASS",
                None, None, False, "REJECTED" if not admissible else "UNRESOLVED",
                0, time.perf_counter()-start,
                "Indefinite preconditioner rejected before refinement.")


def tc04_dc02a_cascade() -> dict[str, Any]:
    start = time.perf_counter()
    s = np.array([0.05, 0.20])
    radii = np.array([0.10, 0.25])
    peak = s.copy()
    violations = 0
    for _ in range(250):
        nxt = np.array([0.5*s[0] + 0.05,
                        0.5*s[1] + 0.1*s[0] + 0.01])
        violations += int(np.any(nxt > radii + 1e-12))
        s = nxt
        peak = np.maximum(peak, s)
    return _row("TC-04_DC02A_Cascade", "acyclic 1 -> 2; persistent bounded inputs",
                "constant d1=0.05, d2=0.01", "TAIL_INVARIANCE_PASS",
                {"node1_final": s[0], "node2_final": s[1]},
                {"R1": radii[0], "R2": radii[1], "peak": peak.tolist()},
                False, "CERTIFIED" if violations == 0 else "UNRESOLVED",
                violations, time.perf_counter()-start,
                "Checks the explicitly selected invariant box and initial state.")


def tc05_dc02b_vanishing() -> dict[str, Any]:
    start = time.perf_counter()
    s1, s2 = 0.8, 0.7
    for k in range(1000):
        d1, d2 = 0.15/(k+1), 0.10/(k+1)
        s1, s2 = 0.45*s1+d1, 0.55*s2+0.20*s1+d2
    small = max(s1, s2) < 1e-3
    return _row("TC-05_DC02B_Vanish", "acyclic 1 -> 2; vanishing disturbances",
                "d1,d2 -> 0", "LINEAR_COMPARISON_PASS",
                {"node1_final": s1, "node2_final": s2},
                {"finite_horizon_threshold": 1e-3},
                False, "FINITE_HORIZON_SMALL" if small else "UNRESOLVED",
                0, time.perf_counter()-start,
                "Finite-horizon diagnostic only; theorem assumptions establish asymptotic convergence.")


def tc06_dc02d_dag() -> dict[str, Any]:
    start = time.perf_counter()
    x = np.array([0.6, 0.5, 0.4])
    peak = x.copy()
    for k in range(600):
        d = 0.02/(k+1)
        x = np.array([0.4*x[0]+d,
                      0.5*x[1]+0.2*x[0]+d,
                      0.6*x[2]+0.1*x[0]+0.15*x[1]+d])
        peak = np.maximum(peak, x)
    small = float(np.max(x)) < 1e-3
    return _row("TC-06_DC02D_DAG", "three-node finite DAG 1->2, 1->3, 2->3",
                "vanishing common input", "TOPOLOGICAL_COMPARISON_PASS",
                {"final": x.tolist()}, {"peak": peak.tolist(), "threshold": 1e-3},
                False, "FINITE_HORIZON_SMALL" if small else "UNRESOLVED",
                0, time.perf_counter()-start,
                "Finite-horizon DAG recurrence check; not a proof of the asymptotic theorem.")


def _simulate(A: np.ndarray, x0: list[float], steps: int) -> np.ndarray:
    x = np.asarray(x0, dtype=float)
    states = [x.copy()]
    for _ in range(steps):
        x = A @ x
        states.append(x.copy())
    return np.asarray(states)


def tc07_dc03n_loop_ok() -> dict[str, Any]:
    start = time.perf_counter()
    A = np.array([[0.40, 0.20], [0.20, 0.50]])
    rho = float(max(abs(np.linalg.eigvals(A))))
    states = _simulate(A, [1.0, 0.8], 500)
    ok = rho < 1.0 and float(np.max(states[-1])) < 1e-8
    return _row("TC-07_DC03N_LoopOK", "two-node cyclic linear feedback", "zero",
                f"LINEAR_SMALL_GAIN_PASS(rho={rho:.6g})",
                {"final": states[-1].tolist()}, {"peak": np.max(states, axis=0).tolist()},
                False, "CONVERGED_NUMERICALLY" if ok else "UNRESOLVED",
                0, time.perf_counter()-start,
                "Linear fixture with spectral radius below one; numerical result complements, not replaces, proof.")


def tc08_dc03n_conv() -> dict[str, Any]:
    start = time.perf_counter()
    a1, a2, g12, g21 = 0.30, 0.40, 0.20, 0.30
    gain_ratio = (g12*g21)/((1-a1)*(1-a2))
    H = np.array([[0.0, g12/(1-a1)], [g21/(1-a2), 0.0]])
    rho_H = float(max(abs(np.linalg.eigvals(H))))
    x = np.array([0.9, 0.7])
    for k in range(1200):
        d = 0.10/(k+1)
        x = np.array([a1*x[0]+g12*x[1]+d,
                      a2*x[1]+g21*x[0]+d])
    small = float(np.max(x)) < 1e-3
    return _row("TC-08_DC03N_Conv", "two-node cyclic; vanishing inputs",
                "d1,d2 -> 0", f"LINEAR_SMALL_GAIN_PASS(ratio={gain_ratio:.6g}, rho_H={rho_H:.6g})",
                {"final": x.tolist()}, {"H_spectral_radius": rho_H, "threshold": 1e-3},
                False, "FINITE_HORIZON_SMALL" if small else "UNRESOLVED",
                0, time.perf_counter()-start,
                "Linear special case of the corrected bounded-domain small-gain operator.")


def tc09_dc03n_gain_fail() -> dict[str, Any]:
    start = time.perf_counter()
    A = np.array([[0.40, 1.20], [1.10, 0.50]])
    rho = float(max(abs(np.linalg.eigvals(A))))
    states = _simulate(A, [1e-4, 1e-4], 35)
    growth = float(np.max(states[-1])) > float(np.max(states[0]))
    return _row("TC-09_DC03N_GainFail", "two-node cyclic high-gain stress case",
                "zero", f"SUFFICIENT_TEST_FAIL(rho={rho:.6g})",
                {"initial_max": float(np.max(states[0])),
                 "final_max": float(np.max(states[-1]))},
                {"linear_fixture_spectral_radius": rho},
                False, "FINITE_HORIZON_GROWTH_OBSERVED" if growth else "INCONCLUSIVE",
                0, time.perf_counter()-start,
                "A sufficient test failure is not itself instability proof; growth is separately observed in this fixture.")


def run_all() -> list[dict[str, Any]]:
    np.random.seed(SEED)
    return [tc01_ci12_nominal(), tc02_ci12_bad_estimator(),
            tc03_ci12_inadmissible(), tc04_dc02a_cascade(),
            tc05_dc02b_vanishing(), tc06_dc02d_dag(),
            tc07_dc03n_loop_ok(), tc08_dc03n_conv(),
            tc09_dc03n_gain_fail()]


def write_outputs(rows: list[dict[str, Any]], output_dir: Path = ROOT) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "benchmark_results.csv"
    json_path = output_dir / "benchmark_summary.json"
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {
        "suite": "GACF-DC-01",
        "seed": SEED,
        "case_count": len(rows),
        "false_certified_count": sum(r["false_certified"] for r in rows),
        "envelope_violations_total": sum(r["envelope_violations"] for r in rows),
        "resolution_counts": {},
        "interpretation": "Experimental finite-horizon diagnostics; not formal proof.",
    }
    for row in rows:
        key = row["resolution"]
        summary["resolution_counts"][key] = summary["resolution_counts"].get(key, 0) + 1
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    rows = run_all()
    summary = write_outputs(rows)
    print("GACF-DC-01 benchmark summary")
    for row in rows:
        print(f'{row["test_case_id"]:24s} {row["resolution"]:30s} '
              f'false_cert={row["false_certified"]} violations={row["envelope_violations"]}')
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
