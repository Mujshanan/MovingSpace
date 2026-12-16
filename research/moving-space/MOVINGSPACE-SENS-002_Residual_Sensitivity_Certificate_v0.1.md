# MOVINGSPACE-SENS-002 — Residual-Based Sensitivity Certificate for a Moving-Space Truss

**Version:** 0.3  
**Date:** 16 December 2026  
**Status:** corrected analytical derivation plus finite-dimensional regression benchmark; not interval-validated and not a continuum-FEM certificate  
**Branch:** `research/movingspace-sens-002-certified-estimator`

## 1. Objective

Replace inaccessible exact-error terms in the projector moving-space bound with residual quantities that can be computed from the assembled operator, load, discrete state, and discrete sensitivity.

The first benchmark is a parameterized, two-dimensional, linear-elastic truss with fixed connectivity. Its geometry, stiffness, affine support lifting, and reduced Galerkin trial space all depend on one scalar parameter. The benchmark has five free structural degrees of freedom and a four-dimensional moving trial space.

This is a finite-dimensional Galerkin reduction of a fully assembled truss model. It is not yet a continuum elasticity discretization-error certificate.

## 2. Fixed-reference problem and support lifting

After eliminating prescribed support degrees of freedom, let the free-coordinate problem be

\[
A_\theta x_\theta=F_\theta,
\qquad A_\theta=A_\theta^T\succ0.
\]

For a structural stiffness matrix partitioned into free and constrained coordinates,

\[
A_\theta=K_{ff,\theta},\qquad
F_\theta=f_{f,\theta}-K_{fc,\theta}g_{c,\theta},
\]

where \(g_c\) is the prescribed support displacement (affine lifting). Its derivative is

\[
F'_\theta=f'_{f,\theta}
-K'_{fc,\theta}g_{c,\theta}
-K_{fc,\theta}g'_{c,\theta}.
\]

Thus support/lifting sensitivity is included in the transformed right-hand side. Omitting the last term is incorrect whenever the prescribed support motion is nonzero.

Let the reduced Galerkin approximation lie in a differentiable moving trial space:

\[
x_{h,\theta}=B_\theta q_\theta,\qquad
B_\theta^T(A_\theta x_{h,\theta}-F_\theta)=0.
\]

The derivative of the total reduced state is

\[
x'_{h,\theta}=B'_\theta q_\theta+B_\theta q'_	heta.
\]

Differentiating the reduced Galerkin equation gives

\[
\begin{aligned}
(B_\theta^TA_\theta B_\theta)q'_\theta
={}&B_\theta'^T r_\theta
-B_\theta^TA_\theta B'_\theta q_\theta\\
&-B_\theta^T(A'_\theta x_{h,\theta}-F'_\theta),
\end{aligned}
\]

where \(r_\theta=F_\theta-A_\theta x_{h,\theta}\). The middle term is essential: it arises because the trial basis itself moves inside the derivative of \(A_\theta x_{h,\theta}\). Omitting it would produce an incorrect reduced sensitivity equation. The implementation below differentiates the complete reduced matrix and right-hand side and therefore includes this term. The formula retains both trial-space motion and the support/lifting derivative in \(F'\).

## 3. Residual-based estimator theorem

Fix a parameter value and suppress its subscript. Assume:

1. \(A=A^T\succ0\) on the fixed reference free-coordinate Hilbert space.
2. The exact state solves \(Ax=F\).
3. The exact sensitivity solves \(Ax'=F'-A'x\).
4. \(x_h\) and \(x_h'\) are any computed state and sensitivity vectors; in the benchmark they are obtained by differentiating the moving-space Galerkin equations above.
5. The residuals and matrix/operator norms below are evaluated exactly, or are replaced by independently validated upper bounds in an implementation claiming numerical certification.

Define

\[
r_0=F-Ax_h,
\qquad
r_1=F'-A'x_h-Ax_h'.
\]

Use the energy norm and its dual:

\[
\|v\|_A=(v^TAv)^{1/2},\qquad
\|r\|_{A^{-1}}=(r^TA^{-1}r)^{1/2}.
\]

Define the relative operator-derivative factor

\[
L_A=\|A^{-1/2}A'A^{-1/2}\|_2.
\]

**Theorem (finite-dimensional residual sensitivity bound).**

\[
\boxed{\|x_h-x\|_A=\|r_0\|_{A^{-1}}}
\tag{1}
\]

and

\[
\boxed{
\|x_h'-x'\|_A
\le
\|r_1\|_{A^{-1}}+L_A\|r_0\|_{A^{-1}}.
}
\tag{2}
\]

**Proof.** Let \(e=x_h-x\). Since \(Ax=F\),

\[
Ae=Ax_h-F=-r_0.
\]

Therefore \(\|e\|_A^2=e^TAe=r_0^TA^{-1}r_0\), proving (1).

Let \(e'=x_h'-x'\). The exact sensitivity equation gives

\[
Ae'=Ax_h'-F'+A'x.
\]

Using the definition of \(r_1\) and \(e=x_h-x\),

\[
Ae'=-r_1-A'e.
\]

Consequently,

\[
\begin{aligned}
\|e'\|_A
&=\|Ae'\|_{A^{-1}}\\
&\le \|r_1\|_{A^{-1}}+\|A'e\|_{A^{-1}}\\
&\le \|r_1\|_{A^{-1}}
+\|A^{-1/2}A'A^{-1/2}\|_2\,\|e\|_A.
\end{aligned}
\]

Apply (1) to obtain (2). \(\square\)

### Interpretation

The estimator does not need the unknown exact state or exact sensitivity. It uses:
- the primal equilibrium residual \(r_0\);
- the differentiated equilibrium residual \(r_1\);
- a bound on the relative derivative of the stiffness operator.

The moving-space and lifting terms enter through the actual differentiated discrete vector \(x_h'\) and the total derivative \(F'\). They are not omitted or approximated by a fixed-space derivative.

This is a finite-dimensional residual theorem. Its algebraic exactness does not automatically make floating-point evaluations certified. A validated implementation must upper-bound the dual residual norms and \(L_A\), including the SPD lower spectral bound, using interval arithmetic or another justified enclosure method.

## 4. Structural benchmark definition

The regression benchmark assembles a four-node, six-member planar truss:

- fixed connectivity;
- geometry parameter \(\theta\) moves the two upper nodes;
- constant member axial rigidity;
- node 0 pinned in both directions;
- node 1 restrained vertically;
- nonzero parameter-dependent vertical support settlement at node 1;
- five free structural degrees of freedom;
- rank-four parameter-dependent reduced trial basis.

The analytic derivative of each bar stiffness is computed from

\[
L'=n^Td',\qquad
n'=\frac{d'-nL'}{L},
\]

and

\[
k_e=\frac{EA}{L}
\begin{bmatrix}
nn^T&-nn^T\\-nn^T&nn^T
\end{bmatrix}.
\]

The benchmark separately checks:
1. analytic assembled stiffness and transformed-load derivatives against central differences;
2. differentiated moving-Galerkin sensitivity against central differences of the total displacement, including support displacement;
3. equality of the primal residual dual norm and primal energy error in this finite-dimensional reference problem;
4. the sensitivity residual upper bound (2);
5. failure of fixed-space and zero-lift-derivative shortcuts to reproduce the correct sensitivity.

Finite differences are regression diagnostics only. They are not used to construct either residual bound.

## 5. Exact-rational validation for frozen binary inputs

The branch now includes \`src/movingspace/validated_residual.py\`. It interprets each supplied IEEE-754 matrix/vector entry as its exact binary rational using \`Fraction.from_float\`, then performs the residual and inverse calculations with exact rational arithmetic.

For symmetric positive-definite \(A\), the implementation verifies positive definiteness by exact rational \(LDL^T\) pivots. It computes the dual residual quadratic forms exactly. To avoid a floating-point eigenvalue computation, it uses

\[
\|A^{-1/2}A'A^{-1/2}\|_2
\leq \|A^{-1}\|_2\|A'\|_2
\leq \|A^{-1}\|_\infty\|A'\|_F.
\]

The inverse infinity norm is computed exactly. The Frobenius norm and dual norms are returned as rational upper bounds using integer-square-root rounding. Thus the resulting sensitivity bound is an exact-rational upper bound for the finite-dimensional problem whose matrix and vector entries are the supplied binary floats.

**Important boundary:** this validates the algebraic certificate for frozen binary inputs. It does not yet enclose roundoff or modelling error in the earlier geometry-to-stiffness assembly, nor does it certify that the supplied \(A'\) encloses the derivative of the underlying real-valued geometric model. A full geometry-to-matrix interval enclosure remains a separate milestone.

## 6. Scope and limitations

This result is a candidate foundation for a certified estimator, not yet a complete research certificate.

- It is pointwise in the parameter. A uniform interval certificate requires rigorous bounds on \(r_0(\theta)\), \(r_1(\theta)\), and \(L_A(\theta)\) over the entire declared interval.
- The benchmark's full truss solution is an exact reference for the assembled finite-dimensional truss, while the moving four-dimensional trial space is a reduced approximation. It does not bound the error between the truss model and continuum elasticity.
- For continuum FEM certification, the residual dual norm must be replaced or bounded by a reliable functional residual estimator, equilibrated stress/constitutive-relation-error construction, or another proven upper bound in the relevant energy dual norm.
- The estimator is conservative because it uses a triangle inequality.
- If supports change their constrained index set, a differentiable fixed-reference pullback or a separate transfer theorem is required. The present benchmark has fixed support topology and a differentiable nonzero lifting.
- If \(A\) is nonsymmetric, indefinite, or loses coercivity, this theorem does not apply as stated.

## 7. Evidence status and next gates

| Item | Status |
|---|---|
| Residual identity (1) | Proved algebraically under SPD assumption |
| Sensitivity bound (2) | Proved algebraically under stated assumptions |
| Moving trial-space derivative | Implemented in benchmark oracle; reduced sensitivity equation explicitly includes the basis-motion stiffness term |
| Nonzero support/lifting derivative | Included in benchmark |
| Analytic truss stiffness derivative | Implemented; finite-difference regression test added |
| Sensitivity bound numerical regression | Passed in prior CI; exact-rational regression added |
| Exact-rational validation of frozen binary matrix inputs | Implemented; CI verification pending |
| Continuum-FEM CRE/residual estimator | Not implemented |
| Uniform parameter-interval certificate | Not implemented |
| Lean formalization | Deferred until estimator contract is frozen |

### Next milestones

1. Execute tests and CI on this branch; correct any implementation defects.
2. Independently audit the residual theorem and benchmark assembly.
3. Extend exact-rational validation upstream to geometry and stiffness assembly, or add outward-rounded interval enclosures for all assembly operations.
4. Develop uniform-in-parameter bounds over an admissible interval.
5. Replace the finite-dimensional full-truss residual with a continuum-FEM-compatible equilibrated/CRE estimator before making a continuum structural certification claim.
6. Only then formalize the theorem and estimator contracts in Lean and integrate the certificate schema into CAL.

## References and prior-art boundary

The estimator uses established residual/energy-norm reasoning and is not claimed as a new general residual theorem. Its research target is the careful composition of this residual sensitivity bound with moving Galerkin spaces and parameter-dependent support lifting in structural mechanics.

Relevant prior art includes:
- Elliott and Ranner (2021), evolving finite-element spaces and differentiated Ritz projections, DOI: https://doi.org/10.1093/imanum/draa062.
- Lewis, Patera and Peraire (2000), a posteriori finite-element bounds for sensitivity derivatives of PDE outputs, DOI: https://doi.org/10.1016/S0168-874X(99)00043-8.
- Equilibrated/constitutive-relation-error methods for guaranteed elasticity error bounds, to be incorporated in the continuum-FEM extension rather than presumed solved by this finite-dimensional benchmark.
