# Equation-level prior-art comparison: PEDAT-V04A and Lewis–Patera–Peraire (2000)

**Date:** 16 December 2026  
**Purpose:** Determine whether the current PEDAT-V04A closure estimate is sufficiently distinct to support a standalone research paper.  
**Compared source:** R. M. Lewis, A. T. Patera and J. Peraire, “A posteriori finite element bounds for sensitivity derivatives of partial-differential-equation outputs,” *Finite Elements in Analysis and Design* 34 (2000), 271–290, DOI: 10.1016/S0168-874X(99)00043-8. The 1998 NASA/ICASE report NASA/CR-1998-208469 provides an accessible full-text version of the work.

## Executive conclusion

The two results are related but not mathematically identical.

- Lewis–Patera–Peraire (LPP) estimate **a scalar output sensitivity** (s'(eta)=\ell(u'(eta))), using a coupled primal/sensitivity variational system, an adjoint system, hybrid flux reconstruction, and computable lower/upper estimators.
- PEDAT-V04A estimates the **full Hilbert-space norm of the derivative of a Galerkin state error**, (\|\dot e\|_{b_0}), under exact fixed-reference Galerkin orthogonality. It obtains a projection/complement decomposition and a root-sum-square inequality.

Thus LPP does not directly state Theorem 3.1 in its present vector-norm form. However, LPP is direct prior art for rigorous a posteriori control of sensitivity derivatives in FEM. PEDAT's present theorem is also an elementary consequence of differentiated orthogonality plus Hilbert projection geometry. Its closure extension is mathematically valid under the stated assumptions, but in conventional finite-element spaces the trial space is finite-dimensional and already closed. Merely allowing a nonclosed, potentially infinite-dimensional linear trial space is unlikely to constitute sufficient applied numerical-analysis novelty on its own.

**Decision:** Do not submit the current theorem as a standalone “new certified sensitivity bound” paper. Preserve it as a lemma/tool within a stronger moving-space sensitivity theory. The paper should be repositioned around a genuinely new moving-space mechanism, if that mechanism can be proved and shown not to reduce to standard ALE transport or known evolving-FE theory.

## 1. Problem and target quantity

### LPP (2000)

The parameter-dependent PDE is written in weak form as
[
a(u,v;\beta)=\langle f,v\rangle.
]
The sensitivity function (U=\partial_\beta u) satisfies
[
a(U,V)=\langle f',V\rangle-a'(u,V).
]
The target is a linear functional of the sensitivity:
[
s'(\beta)=\ell(U).
]
The paper constructs rigorous lower and upper bounds for this scalar output sensitivity. The full paper introduces a product-space formulation for ((u,U)), then a product-space adjoint, hybrid fluxes and reconstructed errors. See equations (2.1)–(2.10), (3.3)–(3.4), and (4.11)–(4.20) in the NASA report.

### PEDAT-V04A

Let (e(t)=\widehat y_h(t)-\widehat y(t)), where the pulled-back Galerkin space is fixed and the bilinear form varies with (t). The target is
[
\dot e=\dot{\widehat y}_h-\dot{\widehat y},
qquad
\|\dot e\|_{b_0}.
]
This is a state-space error norm, not a scalar output sensitivity. The estimate is
[
\|\dot e\|_{b_0}
\leq
\sqrt{\beta^2\delta_{0,V}^2+\bar\delta_1^2}.
]

**Comparison:** different target quantities. A bound on \\(\ell(\dot e)\\) could be derived from a vector-norm bound and continuity of \\(\ell\\), but LPP's output-specific procedure is designed to be sharper and more computationally efficient than a generic norm bound. Conversely, LPP's scalar output bounds do not by themselves establish PEDAT's full vector-norm estimate.

## 2. Assumption-by-assumption comparison

| Issue | LPP (2000) | PEDAT-V04A | Consequence |
|---|---|---|---|
| PDE/operator | 1D coercive convection-diffusion-reaction model in the worked analysis; parameter-dependent coefficients and forcing | Abstract bounded bilinear forms on a real Hilbert space | PEDAT is more abstract in the operator setting, but abstraction alone is not novelty |
| Parameter dependence | Derivatives (a'), (f') enter the sensitivity equation | Operator-norm derivative (b'_0) of the pulled-back bilinear form | Both explicitly differentiate the variational problem |
| Sensitivity unknown | (U=u'), solved through a differentiated variational equation | (dot y_h), (dot y), and their difference (dot e) | Related sensitivity equations, different error target |
| Discrete spaces | Explicit finite-dimensional coarse/fine FE spaces and broken product spaces | One fixed linear trial subspace (\widehat V_h), not assumed closed | PEDAT's nonclosed-space generality is not needed for ordinary finite-dimensional FE spaces |
| Orthogonality | Galerkin equilibrium and residual constraints are used in the product-space estimator | Exact Galerkin orthogonality (\widehat b_t(e(t),v_h)=0) for every trial vector and all nearby (t) | PEDAT differentiates exact orthogonality directly |
| Error representation | Coarse/fine state and sensitivity errors; reconstructed errors and adjoint errors | Derivative of the exact Galerkin error | Not identical |
| Bound object | Scalar (s'_\pm) enclosing (s'_h) (and asymptotically the exact target under stated conditions) | Norm upper bound for (\dot e) | LPP is output-oriented; PEDAT is full-state norm-oriented |
| Estimator construction | Primal/sensitivity solve, adjoint solve, hybrid fluxes, reconstructed error solves | Abstract constants (\beta,\delta_{0,V},\bar\delta_1) | LPP gives a concrete computational procedure; PEDAT's quantities are not yet computable certificates |
| Rigor | Rigorous lower/upper bounds in specified cases; asymptotic bounds in more general cases as detailed in Section 5 | Theorem is rigorous under A1–A4-c, but no computable certified inputs are supplied | Do not equate PEDAT's abstract inequality with an implemented certified estimator |
| Geometry motion | Fixed physical interval in the model problem; coefficient/forcing parameter dependence | Moving domains can be pulled back to a reference domain | A potential extension axis for PEDAT, but ALE/evolving-FE literature must also be compared |
| Numerical evidence | Detailed 1D numerical studies and complexity discussion | Manufactured example specified; benchmark not yet run | PEDAT has no numerical validation yet |

## 3. Equation-level correspondence

### 3.1 LPP sensitivity equation versus differentiated Galerkin equation

LPP differentiates the continuous weak problem:
[
a(U,V)=\langle f',V\rangle-a'(u,V).
]
The same differentiation principle underlies PEDAT. For a parameterized form and load (b_t(y(t),v)=\ell_t(v)), differentiation gives
[
b_0(\dot y,v)=\dot\ell_0(v)-b'_0(y,v).
]
For the discrete problem, the corresponding equation holds for all (v_h\in V_h). Subtracting continuous and discrete equations yields the sensitivity-error relation. In the special case of a parameter-independent pulled-back load, the right-hand-side derivative cancels and the error equation is driven by the derivative form acting on the baseline error.

This is standard sensitivity-equation algebra, not a new result by itself. LPP already uses the differentiated weak problem and explicitly couples primal and sensitivity unknowns in its product-space form.

### 3.2 LPP product-space formulation versus PEDAT's direct projection argument

LPP's equations (2.9)–(2.10) combine primal and sensitivity equations into a coupled product-space variational problem. Its estimator then introduces a product-space adjoint and hybrid-flux constraints. The estimator's core is equations (4.11)–(4.20), with bounding properties discussed in Section 5.

PEDAT instead starts from
[
\widehat b_t(e(t),w)=0
]
and differentiates it to obtain
[
b_0(\dot e,w)=-b'_0(e,w).
]
Taking (w=\bar\Pi\dot e) gives
[
\|\bar\Pi\dot e\|_{b_0}
\leq \beta |e|_{\Omega_V}.
]
This is a direct energy/projection estimate. It does not reconstruct an adjoint, a flux, or a computable output enclosure. The method is therefore structurally simpler, but its bound can be much less informative because the orthogonal-complement term is
[
\bar\delta_1=\|(I-\bar\Pi)\dot y\|_{b_0},
]
which is generally an unknown continuous-solution quantity.

### 3.3 What LPP does not establish

The reviewed LPP paper does not directly provide:
- the exact vector inequality in PEDAT Theorem 3.1;
- a theorem for arbitrary possibly nonclosed linear subspaces and their Hilbert closures;
- the particular orthogonal decomposition of the full Galerkin sensitivity error used in PEDAT;
- a moving-domain, fixed-reference-space theorem for the geometry-induced derivative form in PEDAT's notation.

These are differences in mathematical statement. They do not automatically prove that the differences are new or sufficiently consequential for publication.

### 3.4 What PEDAT does not establish

PEDAT does not currently provide:
- LPP-style computable, output-specific lower and upper bounds;
- a primal/adjoint/flux reconstruction procedure;
- a guaranteed estimator for (\bar\delta_1);
- a guaranteed local estimator for (\delta_{0,V});
- mesh-adaptivity or complexity results;
- an analysis of arbitrary moving or remeshed discrete spaces.

Therefore, PEDAT should not be described as improving on or replacing LPP's estimator.

## 4. The closure contribution: validity versus significance

The closure proof has two steps:

1. Extend (\widehat b_t(e(t),v_h)=0) from (v_h\in\widehat V_h) to (w\in W=\overline{\widehat V_h}) by continuity of (\widehat b_t(e(t),\cdot)).
2. Use strong differentiability and closedness of (W) to infer (\dot y_h\in W) from difference quotients in (\widehat V_h).

Both steps are sound under the stated assumptions. However:

- In standard conforming FEM, (V_h) is finite-dimensional and therefore closed. The closure extension adds no content in that principal application.
- Infinite-dimensional nonclosed trial spaces occur in some approximation and variational settings, but the manuscript currently provides no motivating example where this extension is essential.
- The conclusion (\dot y_h\in W) relies on the trial space being fixed in the reference representation. It does not solve a genuinely moving subspace problem in which (V_h(t)) changes with (t).

**Assessment:** mathematically valid generalization, currently weak as a standalone novelty claim.

## 5. Moving-space gap: the more promising research direction

For a genuinely varying subspace (V_h(t)\subset V), the derivative of a discrete solution need not lie in one fixed (W). The difference quotient
[
\frac{y_h(t)-y_h(0)}{t}
]
compares vectors from different spaces. The fixed-space argument used in PEDAT cannot simply be reused.

A promising route is to represent the family by differentiable embeddings or transport maps
[
\Phi_t:V_h(0)\to V_h(t),
]
and write
[
y_h(t)=\Phi_t\widehat y_h(t).
]
Then
[
\dot y_h(0)=\dot\Phi_0\widehat y_h(0)+\Phi_0\dot{\widehat y}_h(0).
]
The derivative has a transport component and a reference-coordinate component. A basis-independent theorem must show that the relevant normal component depends only on the subspace path, not on the choice of basis or parameter-dependent coordinates.

The research programme should rigorously define:
- differentiability of the subspace path (for example, via orthogonal projectors or a gap topology);
- the tangent/normal velocity of the subspace;
- invariance under time-dependent changes of basis;
- the pulled-back differentiated Galerkin orthogonality;
- the additional transport term in the sensitivity-error equation;
- conditions under which the resulting decomposition is stable and computable.

This must be compared directly with ALE formulations and evolving finite element theory, including Elliott–Ranner. The identity previously explored in the project,
[
(I-\Pi)e'=N(\Pi y)-(I-\Pi)y',
]
is a candidate organizing relation, not yet a proved general theorem. Its precise definitions and hypotheses must be established before it is used as a claim.

## 6. Revised novelty statement

The current defensible statement is:

> We give an abstract orthogonal decomposition and an explicit norm estimate for the derivative of a Galerkin state error in a fixed-reference-space setting, under a localized bound on the derivative bilinear form. The result is complementary to output-oriented a posteriori sensitivity bounds: it controls a full state-error norm rather than a selected output derivative. Its closure extension covers nonclosed linear trial spaces, although standard finite-dimensional finite element spaces are already closed.

This statement is accurate but not yet compelling enough for a standalone paper. Do not claim:
- the first certified FEM sensitivity estimate;
- the first a posteriori sensitivity analysis;
- a general theory of moving finite element spaces;
- a computable certificate from the abstract inequality alone.

## 7. Publication decision and action plan

**Decision: conditional hold on standalone Paper 1.** Keep the theorem as a foundational result and redirect the principal paper toward moving-space sensitivity, if a genuinely new theorem can be established.

### Required milestones

1. **Formal audit:** confirm all hypotheses and proof steps of PEDAT-V04A; correct any hidden continuity or domain assumptions.
2. **Subspace-path theory:** define moving spaces through orthogonal projectors or differentiable embeddings and prove basis-gauge invariance.
3. **Moving-space theorem:** derive the full sensitivity-error identity, including transport/normal-velocity terms, with an explicit error bound.
4. **Prior-art comparison:** compare the theorem against Elliott–Ranner, ALE-Ritz, and other evolving-space sensitivity work.
5. **Numerical discriminator:** construct a benchmark where a fixed-reference-space estimate and the moving-space correction give distinguishable, reproducible predictions.
6. **Formalization:** formalize the precise theorem after the mathematical statement is stable.
7. **Estimator:** only then build computable upper bounds and call the result certified.

### Stop/go criterion

Proceed to a standalone submission only if the moving-space theorem:
- is not a direct restatement of a standard ALE material derivative or evolving-FE transport theorem;
- contains a precise basis-invariant statement;
- yields a nontrivial bound or decomposition not already available in the closest literature;
- is demonstrated on a benchmark where the new term matters.

If these conditions are not met, retain PEDAT-V04A as a supporting lemma in a broader paper rather than publishing it separately.

## References

1. R. M. Lewis, A. T. Patera and J. Peraire, “A posteriori finite element bounds for sensitivity derivatives of partial-differential-equation outputs,” *Finite Elements in Analysis and Design*, 34(3–4), 271–290, 2000. DOI: 10.1016/S0168-874X(99)00043-8. Full report: NASA/CR-1998-208469, ICASE Report 98-36, August 1998.
2. C. M. Elliott and T. Ranner, “A unified theory for continuous-in-time evolving finite element space approximations to partial differential equations in evolving domains,” *IMA Journal of Numerical Analysis*, 41(3), 1696–1845, 2021. DOI: 10.1093/imanum/draa062.

## Source locations in the LPP full text

- Problem and sensitivity equations: §§2, equations (2.1)–(2.10), NASA report pp. 3–4.
- Finite element approximation and coarse/fine sensitivity errors: §3, equations (3.1)–(3.4), pp. 4–5.
- Product spaces, hybrid fluxes, primal and adjoint residuals: §4.1–4.2, equations (4.1)–(4.18), pp. 5–7.
- Scalar lower/upper sensitivity estimators: equations (4.19)–(4.20), p. 7.
- Bounding properties and asymptotic convergence: §5.1, equations (5.1)–(5.5), pp. 8–9.
- Numerical experiments: §6, pp. 10 onward.
