# CAP theorem 1 — Moving-Galerkin mapping

## Scope

The Lean project pins Lean 4.19.0 and Mathlib 4.19.0. The proof core is
finite-dimensional and matrix-algebraic. It excludes PDE regularity, coercivity,
continuum Galerkin orthogonality, floating-point roundoff, and engineering
model validity.

## Dimension-correct formalization

The Lean type `Mat m n` is an `m × n` real matrix. A vector in
`R^n` is represented as a single-column matrix `Vec n = Mat n 1`.
The formal system theorem therefore has the exact rectangular dimensions:

- `A(t)`: n × n;
- `V(t)`: n × m;
- `W(t)`: m × n, specialized to `V(t)ᵀ);
- `K(t) = W(t) A(t) V(t)`: m × m;
- `f(t), g(t)`: n × 1;
- `r(t) = W(t)(f(t) - A(t)g(t))`: m × 1;
- `q(t)`: m × 1;
- `u(t) = g(t) + V(t)q(t)`: n × 1.

The theorem `MovingSpaceCAP.differentiated_vector_system` proves, conditional
on differentiability of K, q and r and the pointwise equation K(t)q(t)=r(t),

`Kdot * q(t0) + K(t0) * qdot = rdot`.

The separate `differentiated_reduced_operator` and
`differentiated_reduced_load` lemmas prove the product-rule expansions for
the reduced operator and reduced load. In the Galerkin specialization
`W(t)=V(t)ᵀ), these are the required algebraic terms.

## Remaining formal obligations

The current file is dimension-correct and uses column vectors, but it is not
yet a complete formalization of the original theorem statement:

1. Prove the derivative transport through matrix transpose, so the derivative
   of W is explicitly tied to V-dot-transpose.
2. Prove local invertibility of K(t) near t0 from continuity of K and
   invertibility at t0.
3. Prove differentiability of the local solution q(t)=K(t)⁻¹r(t), rather than
   assuming hq in the differentiated-system identity.
4. Compile with the pinned Lean/Mathlib toolchain and inspect the axiom report. The reconstructed-state derivative is now stated separately in `differentiated_reconstructed_state`.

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
