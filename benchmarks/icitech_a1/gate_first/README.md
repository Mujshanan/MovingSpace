# ICITECH A1 — Gate-First contract harness

## Run record

- Deepnote project: **ICITECH-A1 Material Verification**
- Notebook: **ICITECH A1 — Gate-First Nonlinear Analysis Test**
- Run ID: `bd235437-ba78-4aab-9a79-732a01bdc683`
- Execution status: **success**
- Date: 2026-12-03
- Result: **5 negative fixtures and 2 positive controls passed**

## Scope

This is a synthetic model-admissibility and execution-order harness for the ICITECH A1 beam workflow. It tests whether invalid section dimensions, support coordinates, mesh connectivity, material parameters, and boundary-condition definitions are rejected before instrumented downstream operations.

For all five rejected fixtures, the observed invocation counts were:

`(N_K, N_f, N_solve, N_sens) = (0,0,0,0)`.

Both positive controls were accepted. The regional material-property jump control confirms that a legitimate mechanical/material discontinuity is not automatically treated as a geometric inadmissibility.

## Important limitations

This run does **not** execute OpenSeesPy, assemble a real finite-element stiffness matrix or load vector, solve the ICITECH A1 beam, evaluate a real compliance derivative, or compare a predicted response with the experimental load–deflection curve.

The counters instrument a contract-level stub. The beam geometry and material values are fixture inputs; this is not a reconstructed as-built FE mesh. The result therefore establishes only that the implemented synthetic gate harness enforces its specified ordering.

## Next stage

Replace the stubbed downstream operations with the actual OpenSeesPy adapter and instrument the adapter boundary. Then verify that the same rejection tests prevent calls into the real FE assembly and nonlinear solution routines. Only after that should the accepted reference model be used for response comparison with the experimental benchmark.
