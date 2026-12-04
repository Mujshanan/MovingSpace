# GACF-DC-01 — Decoupled Network Benchmark Harness

Deterministic first-pass numerical benchmarks for the GACF-DC comparison-network results and the preconditioned inverse-stiffness refinement instantiation.

## Layout

- `run_benchmarks.py` — executable TC-01–TC-09 suite
- `test_benchmarks.py` — regression tests for benchmark semantics and guardrails
- `requirements.txt` — minimal runtime/test dependencies
- `benchmark_results.csv`, `benchmark_summary.json` — generated outputs (created on execution)

## Run locally

From the repository root:

```bash
python -m pip install -r benchmarks/gacf_dc_01/requirements.txt
python benchmarks/gacf_dc_01/run_benchmarks.py
python -m pytest -q benchmarks/gacf_dc_01
```

## Test coverage

| Case | Purpose |
|---|---|
| TC-01 | Fixed SPD preconditioned Richardson refinement; exact geometric contraction envelope |
| TC-02 | Deliberately under-reported estimator negative control; false-CERTIFIED audit path |
| TC-03 | SPD admissibility rejection before iteration |
| TC-04 | Acyclic cascade with persistent bounded disturbances and invariant radii |
| TC-05 | Acyclic vanishing-disturbance finite-horizon diagnostic |
| TC-06 | Three-node finite DAG recurrence |
| TC-07 | Cyclic linear feedback with a passing linear small-gain test |
| TC-08 | Cyclic vanishing-input case using the linear special case of the corrected bounded-domain operator |
| TC-09 | High-gain cyclic stress fixture; separately reports sufficient-test failure and observed finite-horizon growth |

## Interpretation rules

1. TC-02 is a synthetic injected negative control, **not** a trained neural-network test.
2. The canonical CI-12 estimator/certificate is not yet frozen in this repository context. TC-01 therefore uses an exact fixed-matrix contraction envelope.
3. A failed sufficient small-gain test is not, by itself, proof of instability. TC-09 reports the selected linear fixture's spectral radius and observed growth separately.
4. `FINITE_HORIZON_SMALL` is not labelled asymptotic convergence. The asymptotic result follows from theorem assumptions, not from a finite simulation.
5. A rejected/inconclusive case is not a false certification.
6. The suite is experimental validation, not a formal proof or a replacement for analytical assumptions.

## Future extensions

- Replace the CI-12 adapter boundary with the frozen estimator and its independent audit protocol.
- Add property-based tests over random SPD matrices, graph topologies and disturbance sequences.
- Add a reproducible experiment manifest (Python/NumPy versions, platform, seed, git SHA).
- Add benchmark families for nonlinear comparison maps and verified bounded-domain small-gain checks.
