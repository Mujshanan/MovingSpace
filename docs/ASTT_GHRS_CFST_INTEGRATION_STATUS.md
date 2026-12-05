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

## Four-member Woodbury benchmark result

Deepnote notebook: ASTT — Four-member Woodbury adapter on original lateral-load spring cube.
Run: `f627b531-908f-4f98-90c7-5e449ab5dfa3` (success).

The notebook reconstructs the 8-node, 28-member complete graph with four vertical members scaled by `kappa`, the bottom four nodes fixed, and unit lateral x-load at each top node. It uses compliance (Q=f^Tq) as the scalar output and reference `kappa_c=1).

For the local interval ([0.9,1.1]), the floating-point calculations reported:
- (lambda_{min}(K_c)=0.3532132804)
- (|G|_2=0.7673931843)
- (|p|_2=|z|_2=1.4576082011)
- (r|G|_2=0.0767393184<1)
- sufficient coercivity lower-bound candidate (0.2532132804>0)
- compliance centre (Q_c=10.2951102785)
- symmetric radius candidate (0.2301215367)
- interval candidate ([10.0649887419,10.5252318152])

Across five sampled (kappa) values, the Woodbury state update agreed with direct solves to a maximum state error of approximately (3.3\times10^{-15}), and the scalar formula error was below (3.6\times10^{-15}). All five direct compliance values were inside the proposed interval.

**Status:** successful numerical validation of the rank-four algebra and local norm-bound calculation for the target lateral-load benchmark. The eigenvalue and matrix norms were obtained with ordinary floating-point routines, so this is not yet a rigorous interval certificate. The matrix Woodbury identity and verified extraction of the norm bounds remain to be formalized/certified.

## Python structural adapter

The repository now includes `benchmarks/spring_cube_woodbury.py`, a reusable numerical adapter for the same 28-member lateral-load benchmark. It assembles (K_0,K_1), constructs the four-column update matrix (U), computes the reference-state reduced matrix (G=U^T K_c^{-1}U), evaluates Woodbury updates, compares them against direct solves, and returns a clearly labelled `numerical_candidate_only` local enclosure.

Regression tests are in `tests/test_spring_cube_woodbury.py`. These tests check assembly consistency, direct-solve agreement, the local scalar bound on the five-point test grid, and refusal to label a wide region as certified when the sufficient conditions fail. NumPy is installed explicitly by the GHRS Python CI workflow.

The adapter is numerical Python code, not a validated interval solver. Its output must not be passed to a safety-critical decision as a rigorous certificate until the matrix identity and all norm/coercivity inputs are independently verified.

## Integrated branch CI

- Lean workflow run `47528657779`: success; Mathlib cache, complete Lean build, and unfinished-proof scan passed with the scalar Woodbury module imported.
- Python workflow run `47529015534`: success; 28 GHRS tests and 5 spring-cube Woodbury adapter tests passed (33 total).

## Matrix Woodbury formalization increment

Added `formal/ASTT/Instances/WoodburyMatrix.lean` and imported it from `formal/MovingSpaceFormal.lean`.

The module defines the inverse candidate without requiring (C^{-1}):
[
(A+BCD)^{-1}=A^{-1}-A^{-1}B(I+CDA^{-1}B)^{-1}CDA^{-1}.
]
It provides separate left- and right-inverse identity theorems and a combined two-sided identity, under explicit two-sided inverse-witness hypotheses for (A) and the reduced matrix (I+CDA^{-1}B). This algebraic theorem is independent of structural mechanics and permits singular/zero update matrices (C).

The Lean 4.19.0 CI run for commit `123623690db1983b1af5a7f38846886200f63dfc` was launched. At the time of this status update it had completed toolchain setup and was still fetching the Mathlib cache; the matrix theorem build result is therefore pending. Do not count the theorem as machine-checked until that run succeeds.
