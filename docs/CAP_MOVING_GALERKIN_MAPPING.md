# CAP theorem 1 — Moving-Galerkin mapping

## Scope

The Lean project pins Lean 4.19.0 and Mathlib 4.19.0. The formalization is
finite-dimensional and algebraic. It excludes PDE regularity, coercivity,
continuum Galerkin orthogonality, floating-point roundoff, and engineering
model validity.

## Componentwise rectangular calculus added

The formalization now contains finite-sum definitions and derivative lemmas
for the producer-shaped rectangular objects:

- `reducedOperatorEntry`: an entry of W A V for W : m×n, A : n×n,
  V : n×m.
- `differentiated_reduced_operator_entry`: entrywise product-rule expansion
  of W A V using finite sums.
- `differentiated_transpose_entry`: derivative of Vᵀ is the transpose of
  the entrywise derivative of V.
- `reducedLoadEntry`: an entry of W(f - A g).
- `differentiated_reduced_load_entry`: entrywise derivative of the reduced
  load, with f and g represented as coordinate functions.
- `differentiated_reconstructed_state_entry`: coordinatewise derivative
  of u = g + V q.
- `differentiated_matrix_action_component` and
  `differentiated_vector_system_component`: componentwise derivative of
  Kq = r and its differentiated identity.
- `differentiated_reduced_coordinates`: assembles the rectangular operator
  and load derivatives into the differentiated reduced-coordinate equation.

The assembled theorem is conditional on differentiability of q. It derives
the reduced-coordinate sensitivity equation from the assembled operator/load
derivatives, but does not yet prove q is differentiable from invertibility.

## Solution-map proof route (pinned Mathlib 4.19)

The next theorem should be proved without assuming differentiability of q.

Let K : ℝ → Matrix (Fin m) (Fin m) ℝ and r : ℝ → (Fin m → ℝ) be
differentiable at t₀, and assume IsUnit (K t₀). Define q(t) by the unique
solution of K(t)q(t)=r(t) wherever K(t) is invertible.

The source inspection of the pinned v4.19.0 Mathlib tag confirms:

- `Continuous.matrix_det` in
  `Mathlib/Topology/Instances/Matrix.lean` proves continuity of the
  determinant from continuity of matrix entries.
- `Matrix.isUnit_iff_isUnit_det` in
  `Mathlib/LinearAlgebra/Matrix/NonsingularInverse.lean` connects matrix
  invertibility to invertibility of its determinant.
- `Matrix.inv_def` defines the nonsingular matrix inverse as
  `Ring.inverse A.det • A.adjugate`.
- `Continuous.matrix_adjugate` and
  `continuousAt_matrix_inv` are also present in
  `Mathlib/Topology/Instances/Matrix.lean`.
- `hasFDerivAt_ringInverse` in
  `Mathlib/Analysis/Calculus/FDeriv/Mul.lean` applies to normed rings with
  `HasSummableGeomSeries`; do not invoke it for matrices until the required
  normed-ring and geometric-series instances are explicitly established.

A conservative proof decomposition is therefore:

1. Prove continuity of t ↦ K(t). Entrywise differentiability implies
   entrywise continuity; assemble with `continuous_matrix`.
2. Apply `Continuous.matrix_det` to obtain continuity of t ↦ det(K(t)).
3. Use nonvanishing at t₀ and continuity of the real determinant to obtain
   a neighborhood where det(K(t)) ≠ 0; use
   `Matrix.isUnit_iff_isUnit_det` to obtain IsUnit(K(t)).
4. Establish differentiability of the determinant and adjugate entrywise.
   Both are finite polynomial expressions in matrix entries: determinant is
   a finite sum over permutations of finite products, and adjugate entries
   are signed determinants of minors.
5. Differentiate the explicit formula
   `K(t)⁻¹ = Ring.inverse (K(t).det) • (K(t)).adjugate`
   on that neighborhood, using scalar inverse differentiability at a
   nonzero real and the product rule.
6. Define q(t) = K(t)⁻¹.mulVec r(t), establish K(t)q(t)=r(t) on the
   neighborhood, and differentiate. The existing componentwise system
   lemma then yields K q' = r' - K' q.

This route is deliberately explicit. It avoids assuming an unverified
normed-ring instance for matrices. The polynomial derivative lemmas and the
assembled solution-map theorem are not yet implemented or compiler-checked.

## Remaining formal obligations

1. Specialize the test map to W(t)=V(t)ᵀ in the assembled theorem, discharging
   its entrywise derivative hypotheses with the transpose lemma.
2. Prove local invertibility of K(t) near t₀ from continuity and
   invertibility at t₀.
3. Prove differentiability of q(t)=K(t)⁻¹r(t), rather than assuming it.
4. Compile with the pinned Lean/Mathlib toolchain, inspect the axiom report,
   and verify there are no proof holes.

Until these are complete and CI passes, do not label the work CAP-verified.

## Producer field mapping

| Mathematical quantity | Producer input/output |
|---|---|
| A(0), A-dot(0) | `a`, `a_dot` |
| V(0), V-dot(0) | `v`, `v_dot` |
| f(0), f-dot(0) | `f`, `f_dot` |
| g(0), g-dot(0) | `g`, `g_dot` |
| K(0), K-dot(0) | derived by reduced-operator assembly |
| r(0), r-dot(0) | derived by reduced-load assembly |
| q(0), q-dot(0) | `reduced_coordinates`, `reduced_sensitivity` |

The Python producer stores floating-point arrays. It does not supply proof
terms for differentiability, matrix assembly correctness, or invertibility.
Those are separate obligations.

## CAL admission requirements

A proof artifact alone is not a CAL PASS. CAL must independently verify:

1. theorem identity and proof artifact hash;
2. Lean/Mathlib toolchain identity;
3. exact dimensions and mapping from certificate fields to theorem variables;
4. the input identity and evidence scope;
5. that the certificate is within the theorem's stated assumptions;
6. independent numerical checks and invalidation state.

The first producer output remains `REFERENCE_CASE_ONLY`. It is not a
PEDAT-V04A estimator, continuum PDE certificate, or engineering-safety
certificate.
