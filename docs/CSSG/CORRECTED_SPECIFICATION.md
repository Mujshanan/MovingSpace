# CSSG — corrected mathematical specification (working revision)

**Status:** Repair draft. The audit baseline remains preserved separately.

## 0. Scope

Work first with a finite-dimensional symmetric matrix field
\(K:\Theta\to\operatorname{Sym}_N(\mathbb R)\) on a metric space
\((\Theta,d_\Theta)\), geometric stratum \(S_{\rm geom}\), safety floor
\(m_{\rm safe}>0\), lower certificate
\(\kappa(\theta)\leq\lambda_{\min}(K(\theta))\), and slack
\(\delta_\kappa=\lambda_{\min}(K)-\kappa\geq0\).

A pairwise Lipschitz certificate must satisfy, for every pair in the geometric stratum,
\[
\|K(\eta)-K(\theta)\|_2
\leq C(\theta,\eta)d_\Theta(\theta,\eta).
\]
The interpreter must produce sound outward enclosures; ordinary floating-point
values and sampled inequalities are not validated certificates.

## 1. Separation spectrum and slack

Define
\[
M_{\rm geom}(\theta)=
\sup_{\eta\in S_{\rm geom}}C(\theta,\eta)d_\Theta(\theta,\eta).
\]
For positive finite excursion and strictly positive certified margin, define
\[
\Sigma_{\mathfrak C}(\theta)=
\log\frac{\kappa(\theta)-m_{\rm safe}}{M_{\rm geom}(\theta)}.
\]
Weyl's inequality gives
\[
\lambda_{\min}(K(\eta))
\geq\kappa(\theta)-M_{\rm geom}(\theta).
\]
Thus \(M_{\rm geom}(\theta)\leq\kappa(\theta)-m_{\rm safe}\)
certifies mechanical safety throughout the geometric stratum.

The exact slack identity is
\[
\lambda_{\min}(K(\theta))-m_{\rm safe}
=(\kappa(\theta)-m_{\rm safe})+\delta_\kappa(\theta).
\]
Therefore actual mechanical safety is equivalent to
\[
\kappa(\theta)-m_{\rm safe}+\delta_\kappa(\theta)\geq0.
\]
This characterizes the closed mechanical stratum. A finite logarithmic spectrum
requires strictly positive certified margin and therefore does not encode the
equality boundary of that closed stratum.

## 2. Restriction and quantitative safety radius

Restriction to \(U\subseteq\Theta\) reduces the supremum defining \(M\).
If \(\theta\in S_{\rm geom}\cap U\), the same \(\kappa\) is retained, and both
excursions are positive and finite, then
\[
M_{\mathfrak C|_U}(\theta)\leq M_{\mathfrak C}(\theta),
\qquad
\Sigma_{\mathfrak C|_U}(\theta)\geq\Sigma_{\mathfrak C}(\theta).
\]

If \(C_{\max}=\sup_{\theta,\eta\in S_{\rm geom}}C(\theta,\eta)<\infty\),
then
\[
S_{\rm geom}\cap\overline B_r(\theta_0)\subseteq S_{\rm mech},
\qquad
r=\frac{\kappa(\theta_0)-m_{\rm safe}}{C_{\max}},
\]
for \(\kappa(\theta_0)>m_{\rm safe}\) and \(C_{\max}>0\).
The case \(C_{\max}=0\) is handled separately as a constant-operator case.

## 3. Exact product certificate

For two factors, use the full Cartesian product geometric stratum and the
Euclidean product metric \(d_\times=(d_1^2+d_2^2)^{1/2}\).
For a source pair and target pair set \(a_i=C_i d_i\), and define
\[
C_\times=
\frac{\max(a_1,a_2)}{\sqrt{d_1^2+d_2^2}}
\]
when the product distance is positive. At zero distance choose any finite value.
For block-diagonal \(K_\times=K_1\oplus K_2\),
\[
\|K_\times(\eta)-K_\times(\theta)\|_2
=\max_i\|K_i(\eta_i)-K_i(\theta_i)\|_2
\leq C_\times d_\times.
\]
On the full Cartesian product domain, taking suprema gives
\[
M_\times=\max(M_1,M_2).
\]
With \(\Delta_i=\kappa_i-m_{\rm safe}>0\),
\[
\Sigma_\times=
\log\frac{\min(\Delta_1,\Delta_2)}{\max(M_1,M_2)}
\leq\min(\Sigma_1,\Sigma_2).
\]
If \(\Delta_1\leq\Delta_2\), then
\[
\Sigma_\times=\Sigma_1-\log\frac{\max(M_1,M_2)}{M_1}.
\]
The active branch is selected by the smaller coercivity margin. This formula
depends on the specified pairwise product certificate; it is not automatic for
arbitrary product certificates.

## 4. Morphisms, exact strata, and forgetful functor

A CSSG morphism retains both a base map \(\phi\) and certificate lift \(\Phi\).
Require typed interpreter compatibility, forward preservation of every declared
stratum, and the stated modulus monotonicity. Include identity lifts and
componentwise composition; verify interpreter compatibility is stable under
composition.

The stratum-exact subcategory adds reflection:
\[
\phi^{-1}(S_\bullet^{\mathfrak C'})=S_\bullet^{\mathfrak C}.
\]
It is a wide subcategory when identities and compositions are retained.

If morphisms are pairs \((\phi,\Phi)\), the forgetful functor is faithful iff
each base map has at most one admissible certificate lift. If distinct lifts
are retained, it is generally non-faithful. Fibers are at least preorders under
certificate tightness; they are lattices only if certificate operations are
closed and preserve interpreter soundness and all morphism conditions.

A non-fullness witness: let source and target both have configuration space
\([0,1]\), the Euclidean metric, full geometric stratum, all other strata true,
and \(m_{\rm safe}=1/2\). Set \(C=C'=1\), \(K=2I,\kappa=2\) on the source
and \(K'=I,\kappa'=1\) on the target. The identity base map is a SpecGeom
morphism, but it violates the required modulus monotonicity
\(\kappa'\geq\kappa\), so it has no CSSG lift. Both cells have positive
finite certified excursions, so this witness does not rely on a zero-excursion
edge case.

A forward-not-reflecting witness: \(\phi(t)=|t|\) from \([-1,1]\), source
geometric stratum \([0,1]\), to target space and stratum \([0,1]\). Use
constant identical stiffness/certificate data \(K=2I,\kappa=2,C=1\).
This gives a forward-preserving lift, but \(-1/2\) is outside the source
stratum and maps inside the target stratum.

## 5. Cocycle as spectral change

For \(f=(\phi,\Phi)\), define
\[
D_f(\theta)=\Sigma_{\mathfrak C'}(\phi(\theta))-\Sigma_{\mathfrak C}(\theta).
\]
Then
\[
D_f=\log\frac{\Delta'}{\Delta}-\log\frac{M'}{M},
\qquad
D_{g\circ f}=D_f+D_g\circ\phi.
\]
This is a cocycle for spectral change, not additivity of the absolute spectrum.
Invariance requires preservation of both margin and excursion. Isometry alone
does not guarantee excursion preservation without domain coverage and
certificate compatibility.

## 6. Theorem R — corrected local chart comparison

The reference family \(K_{\rm ref}(\xi)=K_0+\alpha(\xi)\Delta K\) has
\[
\lambda_{\min}(K_{\rm ref}(\xi))
\geq\lambda_{\min}(K_0)+\alpha(\xi)\lambda_{\min}(\Delta K),
\]
and if \(\alpha\) is \(L_\alpha\)-Lipschitz,
\(C_{\rm ref}=L_\alpha\|\Delta K\|_2\) is valid.

On a neighborhood \(U\), assume a bi-Lipschitz chart \(\chi:U\to\widetilde U\):
\[
\|\chi(\theta_2)-\chi(\theta_1)\|\leq L_\chi d_\Theta(\theta_1,\theta_2),
\quad
d_\Theta(\theta_1,\theta_2)\leq
L_{\chi^{-1}}\|\chi(\theta_2)-\chi(\theta_1)\|.
\]
Also assume
\[
K(\theta)\succeq c_1K_{\rm ref}(\chi(\theta)),\quad c_1>0,
\]
and the separate operator-difference hypothesis
\[
\|K(\theta_2)-K(\theta_1)\|_2
\leq L_{\rm diff}
\|K_{\rm ref}(\chi(\theta_2))-K_{\rm ref}(\chi(\theta_1))\|_2.
\]
Then \(c_1\kappa_{\rm ref}\) is a target lower certificate,
\(C_{\rm target}\leq L_{\rm diff}L_\chi C_{\rm ref}\), and over corresponding
chart domains
\[
M_{\rm target}\leq
L_{\rm diff}L_\chi L_{\chi^{-1}}M_{\rm ref}.
\]
With \(m_{\rm ref}=m_{\rm safe}/c_1\),
\[
\Sigma_{\rm target}\geq
\Sigma_{\rm ref}^{m_{\rm ref}}+
\log\frac{c_1}{L_{\rm diff}L_\chi L_{\chi^{-1}}}.
\]
Pointwise Loewner comparison alone does not imply the operator-difference
hypothesis. This is a local chart/spectral-comparison theorem, not a fibration
theorem unless a projection and local product structure for its fibers are
separately defined.

## 7. Corrected two-dimensional sharpness example

Let \(S_{\rm geom}=[0,1]^2\), \(m_{\rm safe}=1\), and
\[
K(x,y)=
\begin{pmatrix}
2+x+y&xy/2\\
xy/2&2+x+y
\end{pmatrix}.
\]
Its minimum eigenvalue is
\[
\kappa(x,y)=2+x+y-\tfrac12xy.
\]
Both partial derivatives are at least \(1/2\), so \(\kappa_0=2\), attained
at \((0,0)\).

Define
\[
C(\theta,\eta)=\frac{3\sqrt2}{2}
\max\{1+x+y,1+x'+y'\}.
\]
Writing \(K=(2+x+y)I+(xy/2)S\), where \(\|S\|_2=1\), gives
\[
\|K(\eta)-K(\theta)\|_2
\leq|\Delta x+\Delta y|+\tfrac12|\Delta(xy)|
\leq\tfrac{3\sqrt2}{2}\|\eta-\theta\|_2
\leq C(\theta,\eta)\|\eta-\theta\|_2.
\]
Here the last product-difference estimate uses all coordinates in \([0,1]\).

Now \(C_{\max}=9\sqrt2/2\), \(\operatorname{diam}(S_{\rm geom})=\sqrt2\),
so \(C_{\max}\operatorname{diam}=9\). For every anchor,
\(M_{\rm geom}\leq9\) and \(\kappa-m_{\rm safe}\geq1\), hence
\(\sigma\geq1/9\). At anchor \((0,0)\), target \((1,1)\) gives \(Cd=9\);
therefore \(M_{\rm geom}(0,0)=9\) and \(\sigma(0,0)=1/9\).
The uniform bound is attained exactly.

## 8. Conditional numerical coupling

For \(A\subseteq S_{\rm geom}\), anchor \(\theta_0\), define
\(M_A=\sup_{\theta\in A}C(\theta_0,\theta)d(\theta_0,\theta)\) and
\(\Sigma_A=\log((\kappa(\theta_0)-m_{\rm safe})/M_A)\).
If an independent, problem-specific theorem establishes
\(\mathcal R(\theta_0,\theta)\leq\gamma e^{-\Sigma_A}\) throughout \(A\),
and the numerical gate accepts when \(\mathcal R\leq\varepsilon\), then
\[
\Sigma_A\geq\max\{0,\log(\gamma/\varepsilon)\}
\]
implies mechanical safety and numerical acceptance throughout \(A\).
The reuse estimate is an additional PDE/Ritz/FEM perturbation hypothesis,
not a consequence of CSSG itself.

## 9. Interpreter decidability

Sound outward-enclosure acceptance is one-sided sound. Robustly interior points
are eventually accepted if enclosure widths converge to zero. Boundary equality
is not automatically decidable. Tightness of \(\kappa\) alone does not guarantee
a terminating decision procedure.

## 10. Remaining proof obligations

The interpreter-lift types and composition law still require a formal
well-typed definition. The numerical reuse estimate must be proved for the
specific PDE/Ritz/FEM model. Numerical sampling is regression evidence only,
not a proof or validated certificate.
