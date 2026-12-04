# NS-VR-01 — 2D Navier–Stokes Residual-Enclosure Benchmark

## Purpose
Construct a reproducible 2D manufactured-solution benchmark for the direct continuous dual-residual majorant. This is a numerical verification harness, not a claim of a fully validated computer-assisted proof.

## PDE and exact solution
On \(\Omega=(0,1)^2\), \(t\in[0,1]\), \(\nu=10^{-2}\), solve
\[
u_t+(u\cdot\nabla)u-\nu\Delta u+\nabla p=f,\quad
\nabla\cdot u=0,\quad u|_{\partial\Omega}=0.
\]
Set \(p=0\), \(\alpha=10^{-3}\), and
\[
\psi=\alpha e^{-t}\sin^2(\pi x)\sin^2(\pi y),\qquad
u=(\partial_y\psi,-\partial_x\psi).
\]
Define \(f=u_t+(u\cdot\nabla)u-\nu\Delta u\). This makes \(u\) an exact divergence-free no-slip solution.

## Approximate field
Use \(\hat u=c u\), \(c=1.05\). This field remains divergence-free and no-slip but has nonzero error. The exact error is
\[
\|u(t)-\hat u(t)\|_{L^2}^2
=(c-1)^2\frac{3}{8}\alpha^2\pi^2e^{-2t}.
\]

## Weak residual and two valid majorants
For divergence-free tests \(w\in H_0^1(\Omega)^2\), with \(\|w\|_V=\|\nabla w\|_2\), write
\[
\mathcal R(w)=(\hat u_t-f,w)+(\nu\nabla\hat u-\hat u\otimes\hat u,\nabla w).
\]
A general direct flux bound is
\[
\|\mathcal R\|_{V'}\le C_P\|\hat u_t-f\|_2+
\|\nu\nabla\hat u-\hat u\otimes\hat u\|_2,
\quad C_P=\frac{1}{\pi\sqrt2}.
\]
For this smooth divergence-free manufactured family, integrate the flux term by parts and combine before taking norms. The equivalent strong residual is
\[
r_{\rm str}=\hat u_t+(\hat u\cdot\nabla)\hat u-\nu\Delta\hat u-f,
\]
so the sharper benchmark bound is
\[
\|\mathcal R\|_{V'}\le C_P\|r_{\rm str}\|_2.
\]
This second bound correctly vanishes when \(c=1\); the separate-term flux bound need not vanish because it discards cancellation.

Use a conservative Ladyzhenskaya constant \(C_L=2\) in
\[
\|w\|_4^2\le C_L\|w\|_2\|\nabla w\|_2.
\]
The energy estimate is
\[
\|e(t)\|_2^2\le
\exp\!\left(\frac{2C_L^2}{\nu}I_G\right)
\left(E_0+\frac{2}{\nu}I_R\right),
\]
where \(I_G\ge\int_0^1\|\nabla\hat u\|_2^2dt\) and
\(I_R\ge\int_0^1\|\mathcal R(t)\|_{V'}^2dt\).

## Analytic pointwise enclosures
Let \(c=1.05\). On the unit square and \([0,1]\):
- \(|u_i|\le\alpha\pi\);
- \(|\partial_j u_i|\le2\alpha\pi^2\);
- \(|\Delta u_i|\le6\alpha\pi^3\);
- \(|((u\cdot\nabla)u)_i|\le4\alpha^2\pi^3\).

The strong residual has the exact scaling identity
\[
r_{\rm str}=(c-1)u_t+(c^2-1)(u\cdot\nabla)u-(c-1)\nu\Delta u.
\]
Therefore
\[
R^+=C_P\sqrt2\left(
|c-1|\alpha\pi+
4|c^2-1|\alpha^2\pi^3+
6|c-1|\nu\alpha\pi^3
\right)
\]
is a valid time-uniform upper bound for \(\|\mathcal R(t)\|_{V'}\), and \(I_R=(R^+)^2\) for \(T=1\).
Also
\[
I_G\le16c^2\alpha^2\pi^4,\qquad
E_0=(c-1)^2\frac{3}{8}\alpha^2\pi^2.
\]
These are deliberately coarse analytic bounds. The general flux bound \(A+B\) is computed as a secondary diagnostic and compared against the combined strong-residual bound.

## Verification rules
1. Verify all derivatives and the manufactured forcing independently (symbolic expressions and finite-difference spot checks).
2. Compare analytic bounds with high-order tensor Gauss quadrature estimates; quadrature estimates are diagnostic only unless outward-rounded/validated.
3. Compute the exact L2 error and verify it lies below the analytical energy enclosure.
4. Check the exact field case \(c=1\) gives zero strong residual and zero exact error up to arithmetic.
5. Test viscosity positivity, invalid parameters, time-step refinement, and spatial quadrature refinement.
6. Keep certification status disabled unless all constants and arithmetic enclosures are independently justified. Standard floating-point quadrature alone is not a rigorous certificate.

## Scope boundary
This benchmark validates the analytical residual-to-error pipeline for a smooth 2D manufactured solution. It does not validate 3D Navier–Stokes regularity, arbitrary black-box solvers, finite-element residual reconstruction, model discrepancy, or a general-purpose PDE certification package.
