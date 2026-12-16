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

## Remaining formal obligations

1. Specialize the test map to W(t)=V(t)ᵀ in the assembled theorem, discharging
   its entrywise derivative hypotheses with the transpose lemma.
2. Prove local invertibility of K(t) near t0 from continuity and
   invertibility at t0.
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
