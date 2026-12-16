# A Closure-Based Sensitivity-Error Bound for Parameter-Dependent Galerkin Approximations

**Working manuscript — Version 0.1 (16 December 2026)**  
**Status:** internal research draft. The theorem is analytically documented under the assumptions stated below. The Lean formalization is not yet verified, and the moving-domain numerical benchmark has not yet been completed. This draft is not submission-ready.

**Author:** Mujtaba M. Shanan  
**Research code:** [MovingSpace](https://github.com/Mujshanan/MovingSpace)  
**Provisional paper stream:** Paper 1 — Certified Sensitivity for Parametric Finite Element Methods

---

## Abstract

Sensitivity analysis for parameter-dependent Galerkin approximations is complicated by the simultaneous variation of the variational operator, the continuous solution, and the approximation space. In particular, a small state-approximation error does not by itself imply a small error in the directional derivative of that approximation. This paper develops a closure-based estimate for the sensitivity error in a fixed-reference-space formulation. Let \((V,b_0)\) be a real Hilbert space and let \(\widehat V_h\subset V\) be a possibly nonclosed linear trial space, with closure \(W=\overline{\widehat V_h}\). Under operator-norm differentiability of the pulled-back bilinear forms, strong differentiability of the continuous and Galerkin solution paths, a localized bound on the derivative form, and exact pulled-back Galerkin orthogonality, the derivative error admits an orthogonal decomposition. The component in \(W\) is controlled by the localized primal error and the derivative-form bound, while the component orthogonal to \(W\) is controlled by the continuous solution derivative. The resulting estimate is
\[
\|\dot e\|_{b_0}\leq
\sqrt{\beta^2\delta_{0,V}^2+\bar\delta_1^2}.
\]
The argument explicitly permits a nonclosed trial space and identifies the closure step needed to differentiate Galerkin orthogonality on the completed space. A moving-domain scalar-diffusion specialization is derived, including both inverse-Jacobian derivative terms in the pulled-back coefficient. A manufactured one-dimensional example is specified for subsequent numerical verification. The theorem, its formal verification, its numerical realization, and any computable certified estimator are treated as distinct evidence obligations. At the present stage, the mathematical result is analytically documented; Lean verification and completed benchmark results are not claimed.

**Keywords:** parametric finite element method; Galerkin approximation; sensitivity analysis; moving domains; moving approximation spaces; a posteriori error estimation; Hilbert space; orthogonal projection.

---

## 1. Introduction

Parameter-dependent finite element computations are routinely used when geometry, material coefficients, loads, or boundary data vary. In many design and inverse problems, the quantity of interest is not only the computed state but also its derivative with respect to a parameter or a prescribed parameter direction. The reliability of this derivative is a separate question from the reliability of the state itself. A discretization can approximate the state accurately while representing its parameter variation less accurately, especially when the operator and approximation space evolve together.

A useful analysis must distinguish at least four effects:

1. variation of the variational operator;
2. variation of the continuous solution;
3. variation of the discrete approximation and its trial space;
4. error in the computed directional derivative.

The distinction between geometry motion and approximation-space motion is particularly important. A parameter-dependent basis is not itself an invariant description of a trial space: different bases can span the same subspace. Consequently, derivatives of basis vectors may contain gauge-dependent components that do not represent physical motion of the approximation space. A sensitivity analysis should therefore be formulated in terms of the variational problem and the trial subspace, rather than relying on a particular basis representation.

This paper isolates one component of that wider programme. We consider a family of variational problems represented on a fixed reference Hilbert space. The parameter dependence is carried by a family of bounded bilinear forms, while the pulled-back Galerkin trial space is fixed. The main result bounds the derivative of the Galerkin error by combining (i) a localized bound on the derivative of the bilinear form acting on the baseline primal error and (ii) the component of the continuous solution derivative orthogonal to the closure of the trial space.

The result is useful in two ways. First, it gives a clean sensitivity-error decomposition without requiring the original trial space to be closed or finite-dimensional. Second, it makes explicit which quantities must be bounded before the estimate can become a computable certificate. In particular, the theorem alone does not provide certified numerical values for its constants.

### 1.1 Contributions

The present manuscript records a mathematically valid estimate under the assumptions stated in Section 2. Its status as a standalone research contribution is **conditional and not yet established**. The estimate is complementary to output-oriented sensitivity estimators, but its closure generality is not essential for conventional finite-dimensional FEM.

- **Closure-based formulation.** The sensitivity-error argument is carried out on the Hilbert-space closure of a possibly nonclosed linear Galerkin trial space.
- **Orthogonal decomposition.** The sensitivity error is split into a component in the closed trial-space envelope and a component in its orthogonal complement.
- **Root-sum-square estimate.** The in-space component is bounded by a localized primal-error term, while the orthogonal component is exactly controlled by the orthogonal component of the continuous solution derivative.
- **Moving-domain specialization.** For scalar diffusion under a differentiable orientation-preserving domain map, the derivative of the pulled-back diffusion tensor is derived with both inverse-map derivative terms retained.
- **Evidence separation.** The analysis distinguishes an abstract theorem from its Lean formalization, numerical verification, and a fully certified estimator.

The paper does not claim a general theory for arbitrary remeshing, dimension-changing spaces, nonlinear problems, or automatically certified finite element estimators.

### 1.2 Organization

Section 2 states the abstract setting and assumptions. Section 3 proves the closure-based sensitivity-error estimate. Section 4 specializes the derivative-form bound to moving-domain scalar diffusion. Section 5 defines a manufactured one-dimensional benchmark and its analytical derivatives. Section 6 specifies the numerical verification programme and the additional requirements for certified estimator values. Section 7 discusses limitations and extensions. Section 8 records the current verification and reproducibility status.

---

## 2. Abstract setting and assumptions

Let \((V,b_0)\) be a real Hilbert space, with norm
\[
\|v\|_{b_0}=\sqrt{b_0(v,v)}.
\]
Let \(\widehat V_h\subset V\) be a linear subspace. We do not assume that \(\widehat V_h\) is closed or finite-dimensional. Define its closure in the \(b_0\)-norm by
\[
W=\overline{\widehat V_h}^{\,\|\cdot\|_{b_0}}.
\]
Since \(W\) is a closed linear subspace of a Hilbert space, there exists a unique orthogonal projection
\[
\bar\Pi:V\longrightarrow W.
\]

Let \(t\mapsto\widehat b_t\) be a family of bounded bilinear forms on \(V\), defined for \(t\) in a neighbourhood of zero, and let \(\widehat y(t)\in V\) and \(\widehat y_h(t)\in\widehat V_h\) denote the continuous and Galerkin solution paths, respectively. Define the error
\[
e(t)=\widehat y_h(t)-\widehat y(t),\qquad e=e(0).
\]
A dot denotes differentiation at \(t=0\).

We use the following assumptions.

**A1 — differentiability of the bilinear forms.** The map \(t\mapsto\widehat b_t\) is differentiable at zero in the operator norm on bounded bilinear forms, with
\[
\widehat b_0=b_0,
\qquad
\left.\frac{d}{dt}\widehat b_t(u,v)\right|_{t=0}
=b'_0(u,v).
\]
In particular, \(b'_0\) is a bounded bilinear form on \(V\times V\).

**A2 — strong differentiability of the solution paths.** The maps \(t\mapsto\widehat y(t)\) and \(t\mapsto\widehat y_h(t)\) are strongly differentiable at zero as maps into \(V\).

**A3 — localized derivative-form bound.** There are a seminorm \(|\cdot|_{\Omega_V}\) on the relevant subspace of \(V\) and a constant \(\beta\geq0\) such that
\[
|b'_0(u,v_h)|
\leq \beta |u|_{\Omega_V}\,\|v_h\|_{b_0},
\qquad u\in V,\quad v_h\in\widehat V_h.
\]
The continuity in the second argument required to extend this estimate from \(\widehat V_h\) to \(W\) is assumed. For bounded \(b'_0\), this continuity follows from A1 together with the stated seminorm control.

**A4-c — exact fixed-reference Galerkin orthogonality.** For all sufficiently small \(t\),
\[
\widehat b_t(e(t),v_h)=0,
\qquad v_h\in\widehat V_h.
\]
This assumption describes an exact pullback to a fixed reference trial space. It does not cover arbitrary remeshing or an approximate transfer between unrelated discrete spaces.

Define the baseline localized primal-error quantity
\[
\delta_{0,V}=|e|_{\Omega_V},
\]
and the orthogonal-complement derivative quantity
\[
\bar\delta_1
=\|(I-\bar\Pi)\dot{\widehat y}\|_{b_0}.
\]
Both quantities are nonnegative. Their computability and certification are separate from the abstract theorem.

---

## 3. Closure-based sensitivity-error estimate

### 3.1 Extension of orthogonality to the closure

For each sufficiently small \(t\), A4-c gives
\[
\widehat b_t(e(t),v_h)=0
\quad\text{for every }v_h\in\widehat V_h.
\]
Fix \(w\in W\). By definition of the closure, there exists a sequence \((v_n)\subset\widehat V_h\) such that \(v_n\to w\) in \(V\). Since \(\widehat b_t\) is bounded and \(e(t)\in V\),
\[
\widehat b_t(e(t),w)
=\lim_{n\to\infty}\widehat b_t(e(t),v_n)=0.
\]
Thus
\[
\widehat b_t(e(t),w)=0,
\qquad w\in W.
\tag{3.1}
\]

This extension is essential: it allows the orthogonality relation to be differentiated against vectors in the closed space on which the orthogonal projection is defined.

### 3.2 Differentiated orthogonality

Fix \(w\in W\). By (3.1), the scalar-valued function
\[
t\longmapsto\widehat b_t(e(t),w)
\]
vanishes in a neighbourhood of zero. A1 and A2 permit differentiation at zero. The product rule gives
\[
b'_0(e,w)+b_0(\dot e,w)=0,
\qquad w\in W.
\]
Equivalently,
\[
b_0(\dot e,w)=-b'_0(e,w),
\qquad w\in W.
\tag{3.2}
\]

### 3.3 Bound for the component in the closed trial-space envelope

Set
\[
p=\bar\Pi\dot e\in W.
\]
If \(p=0\), the desired bound for this component is immediate. Otherwise, take \(w=p\) in (3.2). Orthogonality of the projection gives
\[
\|p\|_{b_0}^2
=b_0(\dot e,p)
=-b'_0(e,p).
\]
Using the extended A3 estimate,
\[
\|p\|_{b_0}^2
\leq \beta |e|_{\Omega_V}\,\|p\|_{b_0}.
\]
Dividing by \(\|p\|_{b_0}>0\) yields
\[
\boxed{
\|\bar\Pi\dot e\|_{b_0}
\leq\beta\delta_{0,V}.
}
\tag{3.3}
\]

The exact norm identity associated with (3.2) is
\[
\|\bar\Pi\dot e\|_{b_0}
=
\sup_{w\in W\setminus\{0\}}
\frac{|b'_0(e,w)|}{\|w\|_{b_0}},
\tag{3.4}
\]
when \(W\neq\{0\}\). If \(W=\{0\}\), the projected component is zero and is handled separately.

### 3.4 The derivative of the discrete solution belongs to the closure

For every sufficiently small nonzero \(t\), both \(\widehat y_h(t)\) and \(\widehat y_h(0)\) belong to the linear space \(\widehat V_h\). Hence
\[
\frac{\widehat y_h(t)-\widehat y_h(0)}{t}
\in\widehat V_h\subset W.
\]
By A2, these difference quotients converge strongly in \(V\) to \(\dot{\widehat y}_h\). Since \(W\) is closed,
\[
\dot{\widehat y}_h\in W.
\tag{3.5}
\]
Using \(\dot e=\dot{\widehat y}_h-\dot{\widehat y}\), equation (3.5) implies
\[
(I-\bar\Pi)\dot e
=-(I-\bar\Pi)\dot{\widehat y}.
\]
Consequently,
\[
\boxed{
\|(I-\bar\Pi)\dot e\|_{b_0}
=\bar\delta_1.
}
\tag{3.6}
\]

### 3.5 Main theorem

**Theorem 3.1 (PEDAT-V04A-∞: closure-based sensitivity-error bound).**  
Let \((V,b_0)\), \(\widehat V_h\), \(W\), \(\bar\Pi\), \(\widehat b_t\), \(\widehat y(t)\), and \(\widehat y_h(t)\) satisfy A1–A4-c. Then
\[
\boxed{
\|\dot e\|_{b_0}
\leq
\sqrt{\beta^2\delta_{0,V}^{\,2}+\bar\delta_1^{\,2}}.
}
\tag{3.7}
\]

**Proof.** Since \(\bar\Pi\) is an orthogonal projection in the Hilbert space \((V,b_0)\), the projected and orthogonal-complement components of \(\dot e\) are orthogonal. Therefore
\[
\|\dot e\|_{b_0}^2
=
\|\bar\Pi\dot e\|_{b_0}^2
+
\|(I-\bar\Pi)\dot e\|_{b_0}^2.
\]
Apply (3.3) to the first term and (3.6) to the second:
\[
\|\dot e\|_{b_0}^2
\leq
\beta^2\delta_{0,V}^{\,2}+\bar\delta_1^{\,2}.
\]
Taking square roots proves (3.7). \(\square\)

### 3.6 Finite-dimensional corollary

If \(\widehat V_h\) is finite-dimensional, then it is closed in \(V\), so \(W=\widehat V_h\). The theorem therefore includes the standard finite-dimensional Galerkin setting as a special case. The closure formulation is stronger in that it does not require finite dimensionality or closedness of the original trial space.

---

## 4. Moving-domain scalar-diffusion specialization

### 4.1 Pullback of the diffusion form

Let \(\widehat\Omega\subset\mathbb R^d\) be a reference domain and let
\[
T_t:\widehat\Omega\longrightarrow\Omega(t)
\]
be an orientation-preserving bi-Lipschitz map. Write
\[
F_t=DT_t,\qquad J_t=\det F_t>0.
\]
Consider scalar diffusion with coefficient \(\kappa(x,t)\). Under the standard reference-domain pullback, the coefficient tensor is
\[
C_t
=
\kappa(T_t,t)J_tF_t^{-1}F_t^{-T},
\tag{4.1}
\]
and the pulled-back bilinear form is
\[
\widehat b_t(u,v)
=
\int_{\widehat\Omega}
\nabla u^T C_t\nabla v\,d\widehat x.
\tag{4.2}
\]

Let \(F=F_0\), \(\dot F=\left.\frac{d}{dt}F_t\right|_{0}\), \(J=J_0\), and
\[
a_t=\kappa(T_t,t),\qquad
\dot a_0
=
\partial_t\kappa(T_0,0)
+
\nabla_x\kappa(T_0,0)\cdot\dot T_0.
\]
The determinant derivative is
\[
\dot J=J\,\operatorname{tr}(F^{-1}\dot F).
\tag{4.3}
\]
Differentiating (4.1), including both inverse factors, gives
\[
\begin{aligned}
C'_0={}&
\dot a_0J F^{-1}F^{-T}
+a_0\dot J F^{-1}F^{-T}\\
&-a_0J F^{-1}\dot F F^{-1}F^{-T}\\
&-a_0J F^{-1}F^{-T}\dot F^TF^{-T}.
\end{aligned}
\tag{4.4}
\]
Both negative terms in (4.4) are required. Omitting either term gives an incorrect derivative except in special cases.

### 4.2 A sufficient localized derivative-form bound

Assume that \(C_0\) is uniformly symmetric positive definite and that \(C'_0\) vanishes almost everywhere outside a measurable region \(\widehat\Omega_V\subseteq\widehat\Omega\). Define
\[
|u|_{\Omega_V,C_0}^2
=
\int_{\widehat\Omega_V}
\nabla u^T C_0\nabla u\,d\widehat x,
\]
and the full energy norm
\[
\|v\|_{C_0}^2
=
\int_{\widehat\Omega}
\nabla v^T C_0\nabla v\,d\widehat x.
\]
A sufficient value for the derivative-form constant is
\[
\beta
=
\operatorname*{ess,sup}_{\widehat\Omega_V}
\left\|
C_0^{-1/2}C'_0C_0^{-1/2}
\right\|_2.
\tag{4.5}
\]
Indeed, pointwise matrix norm control and the Cauchy–Schwarz inequality imply
\[
|b'_0(u,v)|
\leq
\beta |u|_{\Omega_V,C_0}\,\|v\|_{C_0}.
\tag{4.6}
\]
The support condition on \(C'_0\) is essential for this localized estimate. It cannot be inferred merely by selecting a convenient subregion. The PDE specialization also requires sufficient regularity of the map and coefficient, uniform coercivity, differentiability of the pulled-back load and solution paths, and exact transport of the trial space as required by A4-c.

---

## 5. Manufactured one-dimensional example

This section records an analytical test case for checking the pullback derivative. It is not a report of completed numerical results.

Let
\[
\widehat\Omega=(0,1),\qquad
T_t(x)=x+t\phi(x),\qquad
\phi(x)=\tfrac14\sin(\pi x),
\]
and choose
\[
\kappa(x,t)=1+0.3\sin(\pi x)+0.2t\cos(\pi x).
\]
Then
\[
F_t(x)=1+t\phi'(x),\qquad
C_t(x)=\frac{\kappa(T_t(x),t)}{1+t\phi'(x)}.
\]
At \(t=0\),
\[
C_0(x)=1+0.3\sin(\pi x),
\]
and direct differentiation gives
\[
C'_0(x)
=
(0.2-\tfrac{\pi}{4})\cos(\pi x).
\tag{5.1}
\]
The derivative is active throughout the interior apart from its isolated zeros. Therefore the localization region for this example must be the full reference domain:
\[
\widehat\Omega_V=(0,1).
\]
Since \(C_0(x)\geq1\) and \(|\cos(\pi x)|\leq1\), a conservative analytic upper bound is
\[
\beta_{\mathrm{analytic}}
=
\tfrac{\pi}{4}-0.2.
\tag{5.2}
\]

For a manufactured continuous solution
\[
\widehat y(x,t)
=
\sin(\pi T_t(x))e^{-0.4t},
\]
the derivative at zero is
\[
\dot{\widehat y}(x,0)
=
\pi\cos(\pi x)\phi(x)-0.4\sin(\pi x),
\]
and its spatial derivative is
\[
\partial_x\dot{\widehat y}(x,0)
=
-\pi^2\sin(\pi x)\phi(x)
+\pi\cos(\pi x)\phi'(x)
-0.4\pi\cos(\pi x).
\tag{5.3}
\]
These expressions provide independent analytical references for the map, coefficient and manufactured solution derivatives.

The current repository record identifies the benchmark as pending. No computed error table, finite-difference convergence region, quadrature convergence result, or certified estimator value is asserted in this manuscript.

---

## 6. Numerical verification and estimator requirements

The numerical programme must verify the analytical specialization independently before the abstract bound is used as a basis for a certified estimator.

### 6.1 Pullback derivative verification

Implement \(T_t\), \(F_t\), \(J_t\), \(C_t\), and the analytic derivative (5.1). Compare the analytic derivative with central finite differences over a logarithmic sequence of step sizes. Report the full sweep, including the truncation-dominated and roundoff-dominated regimes where observed. Verify orientation preservation over the complete tested parameter interval.

### 6.2 Quadrature and discrete-solve verification

Use a sequence of quadrature orders and document convergence of the assembled bilinear form and solution quantities. Implement a small one-dimensional reference finite element problem with a clearly specified trial space, boundary conditions, load, mesh and solver tolerance. Compare:
- the analytic derivative of the pulled-back coefficient;
- the differentiated discrete variational equations;
- central finite-difference diagnostics of the discrete solution;
- the manufactured continuous derivative where applicable.

Finite quadrature does not automatically establish exact continuous Galerkin orthogonality. The quadrature error and algebraic solver error must therefore be accounted for before any numerical value is labelled as a rigorous bound.

### 6.3 From theorem to a certified estimator

A computable expression of the form
\[
\mathcal E_{\mathrm{cert}}
=
\sqrt{
\beta_{\mathrm{cert}}^2
\delta_{0,V,\mathrm{cert}}^2
+
\bar\delta_{1,\mathrm{cert}}^2
}
\tag{6.1}
\]
is a certified upper bound only if every input is itself a proven upper bound with compatible norms and domains of validity.

In particular:

- A sampled maximum multiplied by a safety factor is not, by itself, a certificate for \(\beta\).
- A global reliable energy estimator may yield a conservative bound for the localized primal-error contribution, but a region-restricted residual estimator is not automatically locally reliable.
- A difference between two sensitivity-grid solutions is an indicator unless a guaranteed tail estimate, including discretization and algebraic errors, is available.
- Geometry approximation, coefficient representation, quadrature, linear-solver error and floating-point effects must be included where they affect the claimed enclosure.

The theorem supplies the analytical structure of the bound. It does not automatically supply the certified values in (6.1).

---

## 7. Discussion, scope and limitations

The closure step avoids an unnecessary closedness assumption on the original trial space. It also clarifies why the derivative of the discrete solution belongs to the closed envelope: its difference quotients lie in the linear trial space, and their strong limit lies in its closure. This argument is independent of a choice of basis.

The estimate separates two mechanisms. The term \(\beta\delta_{0,V}\) measures the effect of the derivative form acting on the baseline error, with localization determined by the support of the operator derivative. The term \(\bar\delta_1\) measures the component of the continuous solution derivative that cannot be represented in the closed trial-space envelope. The root-sum-square combination follows from Hilbert-space orthogonality, rather than from a triangle-inequality estimate.

The fixed-reference assumption A4-c is restrictive by design. It applies when the moving problem and trial space are pulled back exactly to a common reference setting. It does not cover arbitrary remeshing, approximate interpolation between unrelated spaces, or dimension-changing transfer without additional transfer-stability and transfer-error terms. Such cases require a separate analysis and should not be inferred from Theorem 3.1.

The present theorem concerns a linear variational setting with the differentiability and boundedness assumptions stated above. Nonlinear tangent operators, contact, changing active constraints, discontinuous topology changes and nonsmooth parameter dependence require additional hypotheses and are outside the current claim.

Finally, three levels of evidence must remain separate:
1. an analytically established theorem under explicit assumptions;
2. a formally verified proof in a proof assistant;
3. a numerical implementation and estimator whose inputs and error contributions are rigorously bounded.

Completion of one level does not imply completion of the others.

---

## 8. Reproducibility and verification status

The research implementation is maintained in the public MovingSpace repository. The repository is an early research scaffold, not a released certified sensitivity package.

| Component | Status recorded at manuscript preparation |
|---|---|
| Abstract closure-based theorem | Analytically documented under A1–A4-c |
| Moving-domain coefficient derivative | Analytically derived |
| Finite-dimensional moving-Galerkin derivative oracle | Initial test reference |
| Moving-subspace kinematics tests | Initial tests |
| Lean formalization of the full theorem | Not verified |
| Moving-domain numerical benchmark | Pending |
| Certified values of \(\beta\), \(\delta_{0,V}\), and \(\bar\delta_1\) | Not available |
| A posteriori sensitivity estimator | Not implemented or validated |
| Arbitrary remeshing / dimension-changing spaces | Outside current theorem |

A formal verification claim will require a clean build using the pinned Lean and Mathlib toolchain, no unfinished proof placeholders, and an explicit record of the theorem statement and axiom dependencies. Numerical verification will require committed benchmark inputs, scripts, environment information, full finite-difference and quadrature sweeps, and independently reproducible outputs.

**Repository:** https://github.com/Mujshanan/MovingSpace  
**Core theorem record:** `docs/PEDAT_V04A_CLOSURE_THEOREM.md`  
**Development roadmap:** `docs/DETAILED_DEVELOPMENT_ROADMAP_2026-12-09.md`

---

## 9. Conclusions

A closure-based sensitivity-error estimate has been derived for parameter-dependent Galerkin approximations on a fixed reference Hilbert space. Under operator-norm differentiability, strong differentiability of the solution paths, a localized derivative-form bound and exact pulled-back Galerkin orthogonality, the sensitivity error satisfies
\[
\|\dot e\|_{b_0}
\leq
\sqrt{\beta^2\delta_{0,V}^{\,2}+\bar\delta_1^{\,2}}.
\]
The proof uses closure extension of Galerkin orthogonality, a projection estimate for the in-space component, and an exact identity for the orthogonal-complement component. A moving-domain scalar-diffusion specialization identifies the full derivative of the pulled-back coefficient tensor.

The result provides an analytical foundation for a sensitivity-error estimation programme. Formal proof verification, numerical benchmark execution and the construction of certified estimator inputs remain necessary before the framework can be described as computationally certified.

---

## 9. Related work and positioning

The relevant literature falls into three overlapping areas: a posteriori bounds for sensitivity derivatives, evolving finite element spaces and ALE formulations, and guaranteed a posteriori error estimation. These areas establish important prior art. The present result must be positioned as a narrowly scoped closure-based decomposition, not as the first work on sensitivity-error bounds or moving finite element spaces.

### 9.1 A posteriori bounds for sensitivity derivatives

A particularly important predecessor is Lewis, Patera and Peraire (2000), who developed a posteriori finite element bounds for sensitivity derivatives of PDE outputs. Their work explicitly treats error bounds and adaptive procedures for sensitivity derivatives, including rigorous upper and lower bounds in a one-dimensional coercive model problem. This is direct prior art and rules out broad novelty claims such as “the first certified sensitivity-error bound for FEM” or “the first a posteriori sensitivity analysis.” The present manuscript must compare its theorem with their sensitivity-output formulation, assumptions, constants, and discrete/continuous sensitivity treatment before asserting novelty.

The distinction currently visible in the present formulation is that Theorem 3.1 is an abstract Hilbert-space estimate for the derivative of the full Galerkin error, with a possibly nonclosed linear trial space replaced by its closure. It separates the projection of the sensitivity error onto that closure from the orthogonal-complement component of the continuous solution derivative. Whether this is genuinely new relative to the earlier sensitivity-bound framework remains to be established by a full equation-level comparison, not inferred from differences in notation.

### 9.2 Goal-oriented and residual-based error estimation

Becker and Rannacher's optimal-control approach to a posteriori error estimation provides the standard dual-weighted-residual framework for goal quantities. It combines Galerkin orthogonality with adjoint sensitivity factors and local residuals. Grätsch and Bathe review practical a posteriori techniques and emphasize that many commonly used practical estimators are not mathematically proven bounds. Chamoin and Legoll provide a more recent systematic review of computable and mathematically certified FEM error bounds, including equilibrium, residual, recovery and duality-based methods. These works motivate the strict distinction in this manuscript between a theorem, an estimator, and a certified numerical upper bound.

The present estimate is not a replacement for equilibrated-flux or dual-weighted-residual estimators. Such estimators may be needed to produce reliable upper bounds for the primal-error and derivative-complement quantities appearing in (6.1). The theorem supplies a decomposition into which such independently justified bounds may be inserted.

### 9.3 Evolving and moving finite element spaces

Elliott and Ranner develop an abstract theory for continuous-in-time evolving finite element spaces on evolving domains, including material derivatives, transport formulae and error estimates for evolving bulk and surface problems. Their work establishes substantial prior art for evolving FE spaces and ALE-type formulations. The present manuscript's fixed-reference assumption A4-c is more restrictive than a general evolving-space treatment: it assumes exact pullback to one reference trial space. Consequently, this paper does not claim to solve arbitrary moving-mesh, remeshing, or dimension-changing trial-space problems.

The moving-domain diffusion calculation in Section 4 is a specialization of the standard pullback machinery. Its role is to make the derivative-form constant in A3 explicit and to provide a reproducible test case. The coefficient derivative itself is not presented as a new shape-calculus result.

### 9.4 Direct comparison with Lewis–Patera–Peraire (2000)

A separate equation-level comparison is maintained in `research/prior-art/PEDAT_V04A_vs_Lewis_Patera_Peraire_2000.md`. The essential distinction is:

- Lewis–Patera–Peraire bound a scalar output sensitivity using a coupled primal/sensitivity system, adjoint equations, hybrid fluxes, reconstructed errors, and lower/upper output estimators.
- The present theorem bounds the full Hilbert-space norm of the derivative of the Galerkin state error using differentiated orthogonality and an orthogonal projection decomposition.

The statements are not identical, but the earlier work is direct prior art for rigorous FEM sensitivity-error control. The current estimate does not provide the output-specific computable enclosure developed by Lewis–Patera–Peraire. Its closure extension is valid, but ordinary finite-dimensional FE spaces are already closed. Therefore, the current theorem alone is not yet a sufficiently compelling standalone novelty claim.

**Publication decision: conditional hold.** Preserve Theorem 3.1 as a supporting result and redirect the main research contribution toward a basis-invariant moving-space sensitivity theorem. This requires a precise subspace-path definition, transport/normal-velocity terms, invariance under time-dependent basis changes, comparison with ALE/evolving-FE theory, and a benchmark where the new term has a measurable effect. Do not claim that the moving-space theorem is complete.

### 9.4 Provisional novelty assessment

| Candidate claim | Assessment |
|---|---|
| First a posteriori bound for FEM sensitivity derivatives | **Not claimable**; Lewis, Patera and Peraire (2000) are direct prior art |
| First theory of evolving finite element spaces | **Not claimable**; Elliott and Ranner (2021) provide broad evolving-space theory |
| New general theory for arbitrary remeshing or dimension-changing spaces | **Not established**; explicitly outside A4-c |
| Closure-based estimate for the derivative of the full Galerkin error on a possibly nonclosed trial space | **Candidate contribution**; requires exact comparison with prior sensitivity-bound literature |
| Orthogonal root-sum-square decomposition into in-space and complement components | **Candidate contribution**; its novelty and usefulness require comparison and a nontrivial example |
| Moving-domain scalar diffusion pullback derivative | Standard specialization; not a standalone novelty claim |
| Formally verified theorem and certified estimator implementation | Future evidence target; neither is currently complete |

The manuscript's publication decision should depend on the equation-level novelty audit. If the closure-based theorem is a direct corollary or restatement of existing sensitivity bounds, the contribution must be reframed around a genuinely new extension, such as a carefully proved moving-space decomposition, or the paper should not be submitted as a standalone theorem paper.

---

## 10. Conclusions

A closure-based sensitivity-error estimate has been derived for parameter-dependent Galerkin approximations on a fixed reference Hilbert space. Under operator-norm differentiability, strong differentiability of the solution paths, a localized derivative-form bound and exact pulled-back Galerkin orthogonality, the sensitivity error satisfies
\[
\|\dot e\|_{b_0}
\leq
\sqrt{\beta^2\delta_{0,V}^{\,2}+\bar\delta_1^{\,2}}.
\]
The proof uses closure extension of Galerkin orthogonality, a projection estimate for the in-space component, and an exact identity for the orthogonal-complement component. A moving-domain scalar-diffusion specialization identifies the full derivative of the pulled-back coefficient tensor.

The result provides an analytical estimate complementary to output-oriented sensitivity bounds. The equation-level comparison with Lewis–Patera–Peraire (2000) shows that the two targets and constructions differ, but also that sensitivity-error bounding is established prior art. The closure extension is mathematically valid but weak as a standalone contribution for conventional finite-dimensional FEM. The current standalone-paper plan is therefore on conditional hold; the stronger research direction is a basis-invariant moving-space sensitivity theorem. Formal proof verification, numerical benchmark execution and certified estimator inputs remain incomplete.

---

## References

[1] R. M. Lewis, A. T. Patera, and J. Peraire, “A posteriori finite element bounds for sensitivity derivatives of partial-differential-equation outputs,” *Finite Elements in Analysis and Design*, 34(3–4), 271–290, 2000. https://doi.org/10.1016/S0168-874X(99)00043-8.

[2] R. Becker and R. Rannacher, “An optimal control approach to a posteriori error estimation in finite element methods,” *Acta Numerica*, 10, 1–102, 2001. https://doi.org/10.1017/S0962492901000010.

[3] C. M. Elliott and T. Ranner, “A unified theory for continuous-in-time evolving finite element space approximations to partial differential equations in evolving domains,” *IMA Journal of Numerical Analysis*, 41(3), 1696–1845, 2021. https://doi.org/10.1093/imanum/draa062.

[4] T. Grätsch and K.-J. Bathe, “A posteriori error estimation techniques in practical finite element analysis,” *Computers & Structures*, 83(4–5), 235–265, 2005. https://doi.org/10.1016/j.compstruc.2004.08.011.

[5] L. Chamoin and F. Legoll, “An introductory review on a posteriori error estimation in finite element computations,” *SIAM Review*, 65(4), 963–1028, 2023. https://doi.org/10.1137/21M1464841.

---

## Author's completion checklist

- [ ] Freeze notation and theorem statement against the canonical theorem record.
- [ ] Complete an equation-level comparison with Lewis, Patera and Peraire (2000), including their continuous/discrete sensitivity definitions and bound assumptions.
- [ ] Determine whether Theorem 3.1 is genuinely new, a useful reformulation, or a corollary of existing work.
- [ ] Independently audit A1–A4-c and every closure/differentiation step.
- [ ] Complete the Lean proof in a pinned environment; record axioms and build output.
- [ ] Implement the one-dimensional moving-domain benchmark.
- [ ] Run complete finite-difference and quadrature sweeps.
- [ ] Add a nontrivial discrete sensitivity-error study with all bound components reported.
- [ ] Establish reliable upper bounds for every estimator input before using the word “certified”.
- [ ] Expand the literature review to sensitivity analysis, shape calculus, ALE, evolving spaces, and guaranteed estimator construction.
- [ ] Add reproducibility manifest, software versions, data provenance and scripts.
- [ ] Select a target journal only after the contribution and evidence package are mature.
- [ ] Obtain independent technical review before submission.
