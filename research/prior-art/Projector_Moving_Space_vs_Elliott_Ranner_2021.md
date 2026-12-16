# Prior-art audit: projector sensitivity identity versus Elliott–Ranner (2021)

**Date:** 16 December 2026  
**Status:** targeted equation-level audit; not an exhaustive literature review.

## 1. Primary source

C. M. Elliott and T. Ranner, “A unified theory for continuous-in-time evolving finite element space approximations to partial differential equations in evolving domains,” *IMA Journal of Numerical Analysis* 41(3), 1696–1845 (2021), DOI: 10.1093/imanum/draa062. Accepted manuscript: https://wrap.warwick.ac.uk/id/eprint/140413/.

Relevant parts:

- Sections 2.1–2.2: evolving function spaces, transport maps, material derivatives, and transport formulae.
- Section 3.1: abstract discrete method and evolving finite-element spaces.
- Section 3.3: time-dependent Ritz projection.
- Lemma 3.9, equation (3.28): equation for the material derivative of the Ritz projection.
- Sections 4–7: concrete evolving bulk/surface FE spaces, lifts, and evolving triangulations.

## 2. Exact overlap

Elliott–Ranner use time-dependent spaces identified by compatible transport maps. Their material derivative is defined relative to that transport. They derive transport formulae for time-dependent inner products and bilinear forms.

Most importantly, their Lemma 3.9 differentiates the defining Ritz projection relation. Equation (3.28) gives, in their notation,
\[
a_h^\kappa(t;\partial_h^\bullet\Pi_h z,\chi_h)
=
a^\kappa(t;\partial_\ell^\bullet z,\chi_h^\ell)
+b_\ell^\kappa(t;z,\chi_h^\ell)
-b_h^\kappa(t;\Pi_hz,\chi_h).
\]
The proof differentiates the Ritz relation, applies continuous and discrete transport formulae, and uses the Ritz relation again to eliminate the derivative of the test function.

This is direct prior art for differentiating a Galerkin/Ritz projection on a moving finite-element space. It already contains the central phenomenon that the derivative of a projection does not simply commute with the material derivative.

## 3. Relation to the projector formulation

The present note uses a \(C^1\) path of orthogonal projectors \(P(t)\) on one fixed ambient Hilbert space. For \(P=P(0)\), \(Q=I-P\), it defines
\[
N=Q\dot P P.
\]
For a differentiable section \(z(t)\in\operatorname{Ran}P(t)\), it proves
\[
Q\dot z=Nz.
\]

This is the normal component of the derivative of a moving-space section in a fixed ambient representation. It is independent of the chosen basis and independent of tangential coordinate/gauge motion used to represent the same subspace path.

Elliott–Ranner's material derivative instead depends on a selected transport/flow map between evolving spaces. Their framework is substantially broader: evolving ambient domains, time-dependent Hilbert triples, transport formulae, lifts, non-orthogonal Ritz projections, and PDE error estimates. The normal-projector operator can be interpreted as isolating the normal-to-subspace component of a transported derivative after embedding/pullback to a common ambient space.

The moving-space differentiated orthogonality formula in the present note,
\[
(\dot e,v)_H=-\dot b(e,v)-(e,Nv)_H,
\]
is obtained by differentiating exact orthogonality with the canonical test section \(v(t)=P(t)v\). This is a clean Hilbert-space identity, but its structure is closely related to the differentiated Ritz relation and transport corrections already present in Elliott–Ranner.

## 4. What is genuinely different in the current formulation?

The targeted distinction is representational and diagnostic:

1. **Orthogonal projector path:** the geometric motion is represented directly by \(P(t)\), rather than by a chosen basis or a chosen transport map.
2. **Basis-gauge invariance:** \(N=Q\dot P P\) is unchanged under any differentiable invertible basis change \(B(t)\mapsto B(t)G(t)\).
3. **Explicit normal/tangential split:** the derivative error is separated into its component inside the reference trial space and its normal component:
   \[
   P\dot e,\qquad Q\dot e=Ny_h-Q\dot y.
   \]
4. **Sensitivity-error target:** the theorem bounds the full derivative-error norm in a simplified common-Hilbert-space, exact-orthogonality setting.

These are not yet established as novel mathematical contributions. Basis invariance is a natural consequence of representing a subspace by its unique orthogonal projector, and the normal component is closely connected to the geometry of differentiable subspace paths. A stronger contribution would need to prove a result not already implied by the evolving-space/Ritz-projection framework, or deliver a materially new computable sensitivity certificate.

## 5. Scope comparison

| Feature | Projector note v0.1 | Elliott–Ranner (2021) |
|---|---|---|
| Moving trial spaces | Yes, finite-rank \(C^1\) projector path | Yes, abstract evolving FE spaces |
| Common ambient Hilbert space | Required | Uses compatible evolving spaces and transport |
| Geometric representation | Orthogonal projector \(P(t)\) | Flow/transport maps, material derivatives, lifts |
| Basis-gauge independence | Explicit via \(P(t)\) | Transport-based FE basis/material derivative framework |
| Projection type | Orthogonal projection under reference inner product | Coercive-form Ritz projection |
| Differentiated projection relation | Explicit normal-velocity correction | Lemma 3.9, equation (3.28) |
| PDE error analysis | Not yet | Yes, abstract and concrete evolving-domain FE analysis |
| Computable certified sensitivity bound | No | Not the same target as the present proposed bound |

## 6. Revised novelty assessment

**Decision: no novelty claim for Theorem 6.1 as currently stated.**

The theorem is an internally consistent specialization under restrictive assumptions, but the central moving-projection differentiation mechanism is already covered in broader form by Elliott–Ranner. It may still be valuable as:

- a concise projector-based reformulation;
- a basis-gauge-invariant diagnostic for geometry-driven trial-space changes;
- a lemma supporting a later sensitivity-error estimator;
- a bridge between abstract evolving-FE transport and structural-mechanics parameter sensitivities.

A publishable contribution now needs a sharper gap, for example a computable, rigorously bounded sensitivity-error estimator for geometry-parametrized coercive structural mechanics, with explicit treatment of changing trial spaces and support/lifting derivatives, or a theorem covering a class of moving subspaces not handled by the existing transport framework.

## 7. Repository tests already present

The branch already contains:

- \`tests/test_moving_subspace_kinematics.py\`: analytic projector derivative, central-difference check, differentiated projector constraints, gauge invariance, pure basis-gauge motion, and a normal error-derivative identity.
- \`tests/test_moving_galerkin_directional.py\`: moving Galerkin sensitivity against central differences, support/lifting derivative necessity, nontrivial trial-space motion, and parameter-dependent basis-gauge invariance.

These tests are more comprehensive than the proposed standalone two-dimensional rotating-line sanity check in several respects. The rotating-line case is therefore optional as a small exact regression test, not a missing validation category.

This audit inspected the test source but did not execute the test suite. No test-pass claim is made.

## 8. Recommended next work

1. Freeze Theorem 6.1 as a supporting projector identity, not a standalone novelty claim.
2. Execute the existing test suite on the target branch and record exact environment and results.
3. Extend the benchmark from finite-dimensional matrices to a geometry-parametrized structural mechanics example with nonzero support lifting and trial-space motion.
4. Compare the resulting sensitivity estimator—not merely the kinematic identity—with LPP (2000), Elliott–Ranner (2021), and later goal-oriented sensitivity-estimation literature.
5. Formalize only the stable projector identities in Lean after numerical and analytical contracts are fixed.
