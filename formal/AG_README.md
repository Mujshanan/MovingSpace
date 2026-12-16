# AG Formalization Status

## Pinned environment

- Lean toolchain: `leanprover/lean4:v4.19.0`
- Mathlib: not required by the current abstract modules.
- Build command: `lake build MovingSpaceFormal` from this directory.
- Axiom report: `lake env lean MovingSpaceFormal/AG/AxiomAudit.lean`.

## Formal modules

- `MovingSpaceFormal/AG/Fibre.lean`: separates physical admissibility from evidence compatibility and defines their joint evidence fibre. Proves membership, projection and empty-fibre lemmas.
- `MovingSpaceFormal/AG/Decision.lean`: defines certificates directly over an `EvidenceModel` and evidence record. The diameter is characterized as the least natural-number upper bound of all outcome gaps on that fibre. The lower bound has a constructive admissible-pair witness. Proves PASS, FAIL, ABSTAIN and verdict-completeness theorems.
- `MovingSpaceFormal/AG/Examples.lean`: finite two-state fixtures for PASS, FAIL and ABSTAIN; the FAIL fixture exposes a pair in the same evidence fibre.
- `MovingSpaceFormal/AG/Reuse.lean`: proves safe upper-bound inheritance under new-fibre inclusion, lower-witness inheritance when the old witness remains admissible, and the combined CTR preservation theorem.
- `MovingSpaceFormal/AG/AxiomAudit.lean`: prints axiom dependencies for the decision theorems, fibre lemmas, examples and reuse theorems.

## Verification status

The GitHub Actions Lean 4.19 build and direct axiom report passed on the research branch, including the CTR reuse module.

- Core decision theorems: no axiom dependencies.
- Evidence-fibre lemmas: no axiom dependencies.
- CTR upper-bound, lower-witness and combined inheritance theorems: no axiom dependencies.
- Coarse outcome-enclosure lemmas: no axiom dependencies.
- The sharper interval-width arithmetic lemma, its diameter corollary and robust acquisition-closure theorems: depend on Lean's standard `propext` and `Quot.sound` axioms because the current proof uses the `omega` arithmetic tactic. This is not a project-defined axiom or `sorryAx`.
- Evidence-refinement monotonicity/equality theorems: no axiom dependencies.
- Concrete verdict fixtures: depend on Lean's standard `propext` axiom.
- No `sorryAx`, `Classical.choice` or project-defined axiom appears in the audited declarations.

## Scope limits

The current certificate uses `Nat` and a finite toy state model. It verifies the logical contract and the physical/evidence fibre interface, not an engineering analysis. The general real-valued or unbounded diameter, continuous state spaces, cross-mechanism constitutive constraints, ROM/FEM enclosure qualification, ATTS statistical guarantees, CAL certificate verification and CTR preservation theorem remain open proof obligations.

A successful Lean build is not a proof of the physical assumptions supplied to an engineering model, nor is it a structural-safety or code-compliance certificate.
