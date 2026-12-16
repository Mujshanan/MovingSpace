# CAP theorem 1 — Moving-Galerkin mapping

## Scope

The Lean project pins Lean 4.19.0 and Mathlib 4.19.0. The current proof file
contains square-matrix derivative identities only. It excludes PDE regularity,
coercivity, continuum Galerkin orthogonality, floating-point roundoff, and
engineering model validity.

## Current formal proof core

`MovingSpaceCAP.Mat n` is the square real-matrix algebra. The current lemmas
prove the algebraic derivative patterns for:

- a pointwise square-matrix system K(t) q(t) = r(t);
- a three-factor square-matrix product W(t) A(t) V(t);
- a reduced-load square-matrix product W(t)(f(t) - A(t)g(t));
- a reconstructed-state square-matrix pattern g(t) + V(t)q(t).

The differentiated-system identity is conditional on differentiability of
K, q and r and the pointwise system equation. It does not yet prove the
differentiability of q from invertibility of K at the reference parameter.

## Why the rectangular vector theorem is still open

The producer uses rectangular arrays: A is n-by-n, V is n-by-m, q and r are
column vectors, and the reduced system is m-dimensional. The direct
rectangular formulas involve matrix multiplication across different matrix
types and matrix-vector multiplication.

The ordinary `HasDerivAt.mul` rule used by the current square-matrix proof
is stated for multiplication in one normed algebra. It cannot simply be
applied to rectangular matrix products or to `Matrix.mulVec`. The exact
producer-shaped theorem therefore requires a separate componentwise proof
using finite sums (or a proved continuous-bilinear derivative abstraction).
Do not treat the current square-matrix lemmas as the final vector theorem.

## Remaining formal obligations

1. Prove componentwise differentiation of `K(t) *ᵥ q(t)`, with the
   derivative equal to `Kdot *ᵥ q(t0) + K(t0) *ᵥ qdot`.
2. Prove the rectangular operator and load derivative formulas, including
   the transpose relation W(t) = V(t)ᵀ.
3. Prove local invertibility of K(t) near t0 from continuity and
   invertibility at t0.
4. Prove differentiability of q(t)=K(t)⁻¹r(t), rather than assuming it.
5. Prove the rectangular reconstructed-state formula
   `udot = gdot + Vdot *ᵥ q + V *ᵥ qdot`.
6. Compile with the pinned Lean/Mathlib toolchain and inspect the axiom report.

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
