# CAP theorem 1 — Moving-Galerkin mapping

## Scope

The Lean project pins Lean 4.19.0 and Mathlib 4.19.0. The proof work is
finite-dimensional and algebraic. It excludes PDE regularity, coercivity,
continuum Galerkin orthogonality, floating-point roundoff, and engineering
model validity.

## Current formal proof components

The file contains two layers:

1. **Square-matrix algebra lemmas** for the differentiated system, three-factor
   product, reduced-load pattern, and reconstructed-state pattern. These use
   the standard derivative rule within a single square-matrix normed algebra.
2. **A componentwise vector-action lemma.** The function
   `matrixAction K q i = ∑ j, K i j * q j` explicitly expands matrix-vector
   action into finite scalar sums. The theorem
   `differentiated_matrix_action_component` differentiates this sum using
   entrywise derivatives. The theorem
   `differentiated_vector_system_component` then proves, component by
   component, the differentiated identity for K(t)q(t)=r(t).

The componentwise vector theorem is the correct finite-dimensional vector
shape for the reduced-system identity. It avoids incorrectly applying the
same-normed-algebra multiplication rule to rectangular matrix products.

## Remaining formal obligations

1. Prove rectangular reduced-operator and reduced-load derivative formulas
   componentwise, including the transpose relation W(t)=V(t)ᵀ.
2. Prove local invertibility of K(t) near t0 from continuity and
   invertibility at t0.
3. Prove differentiability of q(t)=K(t)⁻¹r(t), rather than assuming it.
4. Prove the reconstructed-state formula componentwise:
   `udot = gdot + Vdot*q + V*qdot`.
5. Compile with the pinned Lean/Mathlib toolchain, inspect the axiom report,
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
