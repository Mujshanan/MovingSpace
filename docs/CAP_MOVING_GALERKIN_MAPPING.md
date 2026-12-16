# CAP theorem 1 — Moving-Galerkin mapping

## Scope

The Lean project pins Lean 4.19.0 and Mathlib 4.19.0. The initial proof core is
finite-dimensional and matrix-algebraic. It deliberately excludes PDE
regularity, coercivity, continuum Galerkin orthogonality, floating-point
roundoff, and engineering model validity.

## Formal theorem core

MovingSpaceCAP.differentiated_matrix_system states that if
K(t) q(t) = r(t) pointwise and the three matrix-valued functions are
differentiable at the reference parameter, then

Kdot * q(t0) + K(t0) * qdot = rdot.

The separate product-rule lemmas derive the three-factor operator derivative
and reduced-load derivative. The test-space basis transpose is represented by
W(t); the intended Galerkin specialization is W(t) = V(t)^T.

**Important formalization boundary:** the first proof core currently uses a
square-matrix right-hand side. A direct Fin n → ℝ column-vector specialization
and the explicit transpose adapter are still required before claiming that the
formal theorem exactly matches the producer's vector-valued API. The Lean files
must compile with no sorry, custom axioms, or unchecked proof holes before
being labelled CAP-verified.

## Producer field mapping

| Mathematical quantity | Producer input/output |
|---|---|
| A(0), A-dot(0) | a, a_dot |
| V(0), V-dot(0) | v, v_dot |
| f(0), f-dot(0) | f, f_dot |
| g(0), g-dot(0) | g, g_dot |
| K(0), K-dot(0) | derived by reduced-operator assembly |
| r(0), r-dot(0) | derived by reduced-load assembly |
| q(0), q-dot(0) | reduced_coordinates, reduced_sensitivity |

The current Python producer stores arrays as floating-point data. It does not
supply proof terms for differentiability, matrix assembly correctness, or
invertibility. Those are distinct obligations.

## Invertibility and solution existence

Invertibility of K(0) is needed to establish local solvability and
differentiability of the solution map under suitable hypotheses. The identity
proof above is conditional on differentiability of q and the pointwise system
equation; it does not itself establish either property. A subsequent CAP lemma
must formalize the finite-dimensional inverse/solution-map argument.

## CAL admission requirements

A proof artifact alone is not a CAL PASS. CAL must independently verify:

1. theorem identity and proof artifact hash;
2. Lean/Mathlib toolchain identity;
3. exact dimensions and mapping from certificate fields to theorem variables;
4. the input identity and evidence scope;
5. that the certificate is within the theorem's stated assumptions;
6. independent numerical checks and invalidation state.

The first producer output remains REFERENCE_CASE_ONLY. It is not a PEDAT-V04A
estimator, continuum PDE certificate, or engineering-safety certificate.
