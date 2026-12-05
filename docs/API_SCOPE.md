# MovingSpace Python API — initial scope

## Current public surface

- `SpringCube`: preserved 8-node, 28-member, 12-free-DOF lateral-load benchmark.
- `solve`: direct floating-point reference solve.
- `solve_woodbury`: rank-four update and comparison against the direct solve.
- `certify_compliance_sensitivity`: computes the existing local enclosure candidate and labels its evidence honestly.

## Evidence contract

The current numerical adapter uses ordinary floating-point matrix solves, norms,
and eigenvalues. Therefore its enclosure is explicitly a **numerical candidate**.
It is not a rigorous interval certificate, a physical safety assessment, a
failure prediction, or a code-compliance check.

The Lean development proves abstract algebraic and operator inequalities under
stated hypotheses. The concrete bridge from rigorously bounded benchmark data
to those hypotheses remains future work.

## Design rule

Keep computation and certification separate. A solver returns a numerical
answer; a verifier returns a status and evidence level. No API may upgrade a
floating-point candidate to a rigorous certificate merely because sampled
solutions lie inside it.
