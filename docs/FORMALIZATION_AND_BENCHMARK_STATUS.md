# PEDAT-V04A formalization and benchmark status

**Status:** first numerical benchmark implementation and first Lean lemma are under review. Neither is a certified estimator or a formalization of the complete PEDAT-V04A theorem.

## Formal proof boundary

The file formal/MovingSpaceFormal.lean proves the orthogonal component-combination step:
\[
\|p+q\|\le\sqrt{(\beta\delta_{0,V})^2+\bar\delta_1^2}
\]
from:
- orthogonality of \(p\) and \(q\);
- \(\|p\|\le\beta\delta_{0,V}\);
- \(\|q\|\le\bar\delta_1\);
- non-negativity of the scalar bounds.

Mathlib is pinned to the Lean 4.19.0-compatible release. The CI workflow retrieves the pinned Mathlib cache, builds the Lean project, and rejects unfinished proof markers.

This is only the terminal Pythagorean aggregation lemma. It does **not** formalize A1–A4-c, differentiability of the pulled-back forms or solutions, extension from the nonclosed trial space to its closure, or derivation of the two component estimates. Those remain explicit future proof obligations.

## Moving-domain benchmark

The Python benchmark implements a P1 finite-element diagnostic for:
\[
T_t(x)=x+0.25t\sin(\pi x),\qquad
\kappa(x,t)=1+0.3\sin(\pi x)+0.2t\cos(\pi x).
\]
The reference-domain coefficient is \(C_t=\kappa(T_t,t)/(1+t\phi'(x))\), with exact manufactured solution \(y(x,t)=\sin(\pi T_t(x))e^{-0.4t}\). The code assembles the pulled-back stiffness and manufactured load, computes the primal energy error, projects the exact state sensitivity into the P1 space, and compares central finite-difference discrete sensitivities with the exact sensitivity.

For this manufactured coefficient:
\[
C_0=1+0.3\sin(\pi x),\qquad
C'_0=(0.2-\pi/4)\cos(\pi x).
\]
The full reference domain is used as the localization region. The analytic coefficient bound is \(\beta=\pi/4-0.2\), using \(C_0\ge1\).

## Interpretation limits

- Quadrature and finite-difference sweeps are numerical diagnostics, not rigorous enclosures.
- The reported root-sum-square value is a theorem-component diagnostic, not a certified continuous error bound.
- The benchmark uses a fixed reference P1 space and does not exercise arbitrary remeshing or dimension-changing spaces.
- A successful benchmark test does not prove A1–A4-c or validate a general PDE solver.
