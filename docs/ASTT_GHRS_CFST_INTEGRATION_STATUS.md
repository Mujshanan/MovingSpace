# ASTT–GHRS–CFST integration release candidate

Status: integration branch; not a release and not merged.

## Preserved Lean components

- ASTT–CRT–GHRS–SCALE Module 06: prefix-bounded product–sum recurrence and unified trajectory theorem.
- Certified reuse step: Neumann perturbation invertibility, residual envelope, one-step transition error.
- ASTT core certified-step contract: CORRECT / REJECT / ABSTAIN.
- CFST discrete fibre-section adapter: linear-elastic section residual, tangent stiffness, a posteriori section-solution bound, and bridge to the common certified-step contract.
- GHRS discrete transition kernel, capped-slack threshold theorem, and multi-stage governance kernel.

## Python components

- GHRS multi-stage reference state machine.
- GHRS finite-path capped-slack reference model.
- GHRS workflow adapter that checks supplied numerical-certificate fields before passing evidence to the GHRS state machine.
- Regression tests for the GHRS contract, multi-stage semantics, capped slack, and workflow adapter.

## Claim boundaries

1. The GHRS Lean transition core uses natural-number resource quantities. The capped-slack theorem is a separate real-valued finite-path result.
2. Module 06 assumes local error recurrences and governance-prefix hypotheses; it proves their trajectory-level composition, not the physical validity of an arbitrary adapter.
3. The generic certified-step contract checks supplied witnesses. It does not calculate a FEM residual, coercivity constant, interval enclosure, or physical truth.
4. The CFST adapter is a discrete linear-elastic fibre-section prototype. Its stability inequality is an explicit adapter obligation. Concrete crushing, steel yielding, confinement, local buckling, connection response, and physical/model fidelity are outside its current scope.
5. The Python GHRSWorkflowAdapter is governance glue. It does not independently verify a domain solver or certify a structural model.
6. The original 28-member lateral-load spring-cube sensitivity run and the separate downward-load interval experiment remain distinct benchmark records. Neither is silently substituted for the other.
7. `ASTT.Instances.WoodburyCertificate` now machine-checks the scalar product bound, symmetric output enclosure, diameter bound, and sufficient coercivity-margin inequality. The matrix Woodbury identity, derivation of the inverse-interaction bound, rigorous input extraction, and application to the lateral-load spring-cube remain unformalized.

## Verification target

Run the Lean 4.19.0 Mathlib build and the GHRS Python regression workflow on this branch. A successful build verifies the integrated formal source files; it does not expand the physical claim boundaries above.
