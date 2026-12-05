# MovingSpace

**MovingSpace** is a Python library for structural sensitivity analysis with an evidence-aware verification layer.

## Install (developer checkout)

```bash
python -m pip install -e .
```

## First benchmark

The initial public API wraps the preserved 8-node, 28-member spring-cube benchmark with four variable vertical members and lateral loading:

```python
import movingspace as ms

model = ms.SpringCube(reference_kappa=1.0, interval_radius=0.1)
reference = model.solve(1.0)
updated = model.solve_woodbury(1.1)
candidate = ms.certify_compliance_sensitivity(model)

print(reference["compliance"])
print(updated["compliance"])
print(updated["state_update_error"])
print(candidate.lower, candidate.upper)
print(candidate.status.value, candidate.rigorous)
```

The API deliberately distinguishes a direct floating-point solve, a Woodbury floating-point update, and an enclosure candidate.

## Evidence status — important

The current spring-cube enclosure uses floating-point matrix solves, norms, and eigenvalues. It is labelled `numerical_candidate_only` and `rigorous=False`. It is **not** a rigorous interval certificate, physical safety assessment, failure prediction, or code-compliance check.

The Lean modules prove abstract algebraic and operator inequalities under explicit hypotheses. A rigorously bounded numerical bridge from the concrete benchmark to those hypotheses is still being developed.

See [the API scope and evidence contract](docs/API_SCOPE.md).

## Architecture

- **Computation:** structural model and numerical solver.
- **Certification:** independent bounds and verification status.
- **ASTT:** mathematical foundation for representation and state transitions.
- **GHRS–SCALE:** admissibility, evidence and controlled progression.
- **Tessera:** downstream engineering automation platform.

The first release is intentionally narrow: make one benchmark reproducible and expose a stable, honest API before expanding to general FEM and IFC workflows.
