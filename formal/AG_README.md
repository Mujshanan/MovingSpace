# AG Formalization Status

- Lean toolchain: `leanprover/lean4:v4.19.0`
- Mathlib: not currently required by the abstract decision module.
- Build command: `lake build MovingSpaceFormal` from this directory (or `lake build` for the package default).
- Axiom report: `lake env lean MovingSpaceFormal/AG/AxiomAudit.lean`.
- First formal module: `MovingSpaceFormal/AG/Decision.lean`.
- Current scope: natural-number decision-bound logic only. The general real-valued fibre diameter, admissibility construction, solver enclosures and engineering instantiations remain future proof obligations.

The CI build is not a proof of the physical engineering assumptions. It verifies only the Lean declarations included in this library.
