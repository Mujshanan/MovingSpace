# Mathematical formulation: 3D spectral diagnostics

This note specifies the mathematical objects implemented by ns3d_spectral. It distinguishes continuum identities, finite-dimensional Fourier identities, and ASTT bookkeeping. It does **not** assert a new Navier–Stokes estimate or a regularity theorem.

## 1. Continuum model

Let the spatial domain be the periodic torus \\(\\mathbb T^3=[0,2\\pi)^3\\). For a sufficiently regular divergence-free velocity field,

\\[
\\partial_t u+(u\\cdot\\nabla)u=-\\nabla p+\\nu\\Delta u,
\\qquad \\nabla\\cdot u=0,
\\qquad \\nu>0.
\\]

Set \\(\\omega=\\nabla\\times u\\). Taking curl gives

\\[
\\partial_t\\omega+(u\\cdot\\nabla)\\omega
=(\\omega\\cdot\\nabla)u+\\nu\\Delta\\omega.
\\]

The strain tensor is

\\[
S=\\frac12\\left(\\nabla u+(\\nabla u)^\\mathsf T\\right).
\\]

For normalized spatial mean \\(\\langle f\\rangle=(2\\pi)^{-3}\\int_{\\mathbb T^3}f\\,dx\\), define

\\[
E_1=\\frac12\\langle |\\omega|^2\\rangle,
\\qquad D_2=\\langle |\\nabla\\omega|^2\\rangle,
\\qquad P=\\langle\\omega\\cdot S\\omega\\rangle.
\\]

For smooth periodic solutions, integration by parts and incompressibility yield the exact identity

\\[
\\boxed{\\frac{dE_1}{dt}=P-\\nu D_2.}
\\]

This is a continuum identity. A snapshot diagnostic computes its constituent quantities; it does not by itself solve the evolution equation.

## 2. Fourier convention and operators

Write

\\[
u(x)=\\sum_{k\\in\\mathbb Z^3}\\widehat u_k e^{ik\\cdot x},
\\qquad
\\widehat u_k=(2\\pi)^{-3}\\int_{\\mathbb T^3}u(x)e^{-ik\\cdot x}\\,dx.
\\]

The NumPy implementation uses an unnormalised forward FFT and an inverse FFT normalized by \\(N^{-3}\\). Thus the discrete Fourier coefficients are the unnormalised FFT coefficients; every product of three inverse-transformed fields carries an overall \\(N^{-9}\\) factor before taking the grid mean.

For each represented wavevector,

\\[
k\\cdot\\widehat u_k=0,
\\qquad
\\widehat\\omega_k=ik\\times\\widehat u_k,
\\]

\\[
\\widehat S_{ij}(k)=\\frac{i}{2}
\\left(k_j\\widehat u_i(k)+k_i\\widehat u_j(k)\\right).
\\]

Reality of the physical velocity requires Hermitian symmetry \\(\\widehat u_{-k}=\\overline{\\widehat u_k}\\), with indices interpreted on the discrete periodic grid. Incompressibility requires \\(k\\cdot\\widehat u_k=0\\).

**Nyquist convention:** the present implementation is intended for represented modes away from even-grid Nyquist planes. A real-valued spectral differentiation convention for occupied Nyquist modes must be specified and tested before treating such modes as supported. Until then, use odd grid sizes or ensure the Nyquist planes are unoccupied. This is an explicit numerical limitation, not a continuum restriction.

## 3. Finite-dimensional stretching identity

For a finite Fourier field with no unresolved aliasing in the retained triad sums, the normalized grid-mean stretching production is

\\[
P_N=\\operatorname{Re}
\\frac{1}{N^9}
\\sum_{k+p+q=0}
\\widehat\\omega_k\\cdot
\\left(\\widehat S_p\\widehat\\omega_q\\right).
\\]

The sum is over **ordered roles**: output vorticity \\(k\\), strain \\(p\\), input vorticity \\(q\\). It is not a sum over unordered triads. Each ordered triple satisfying the exact integer wavevector relation is counted once.

The implementation excludes modulo-wrapped aliases by requiring the represented signed wavevector for \\(q\\) to equal \\(-k-p\\) exactly. This defines a non-aliased finite-dimensional diagnostic. The identity to check numerically is

\\[
P_N=\\left\\langle\\omega_N\\cdot S_N\\omega_N\\right\\rangle_N.
\\]

The equality is a finite-dimensional algebraic identity under the stated Fourier and mode conventions; it is not a continuum estimate.

## 4. Exact eight-way low/high partition

Fix cutoff \\(K_c\\), and define disjoint indicators

\\[
L(k)=\\mathbf 1_{|k|\\le K_c},
\\qquad H(k)=\\mathbf 1_{|k|>K_c}.
\\]

Classify the three roles independently. For \\(a,b,c\\in\\{L,H\\}\\), define

\\[
P_{abc}=\\operatorname{Re}
\\frac{1}{N^9}
\\sum_{\\substack{k+p+q=0\\
k\\in a,\\ p\\in b,\\ q\\in c}}
\\widehat\\omega_k\\cdot
(\\widehat S_p\\widehat\\omega_q).
\\]

Since \\(L(k)+H(k)=1\\) for every represented mode, the eight index sets are pairwise disjoint and exhaustive. Therefore

\\[
\\boxed{P_N=\\sum_{a,b,c\\in\\{L,H\\}}P_{abc}.}
\\]

This is the **Triad Partition Completeness identity**. Its proof is a finite partition argument: expand
\\((L(k)+H(k))(L(p)+H(p))(L(q)+H(q))=1\\) inside the full triad sum. No estimate on the size or sign of any pathway follows from completeness alone.

The four aggregate groups used by the diagnostics are a declared coarsening:

\\[
P_{LLL},\\quad
P_{LLH}+P_{LHL}+P_{HLL},\\quad
P_{LHH}+P_{HLH}+P_{HHL},\\quad P_{HHH}.
\\]

The eight ordered pathways remain the primary data because they preserve the distinct roles of output vorticity, strain and input vorticity.

## 5. ASTT representation descriptor

The current representation descriptor is

\\[
R_k=(N_k,K_{\\max,k},K_{c,k},\\nu_k,\\mathcal F_k),
\\]

where \\(\\mathcal F_k\\) records the Fourier convention. A representation transition records changes in these fields and requests revalidation:

\\[
R_k\\longrightarrow R_{k+1}.
\\]

This metadata is not an admissibility decision. For a declared target functional \\(F\\), exact representation sufficiency would require

\\[
\\Psi_R(X)=\\Psi_R(X')
\\implies F(X)=F(X').
\\]

For this module, candidate targets include \\(E_1,D_2,P_N\\), and the pathway vector
\\((P_{LLL},\\ldots,P_{HHH})\\). A change in grid, cutoff, viscosity or Fourier convention can change these targets and must be revalidated. Increased resolution alone does not establish admissibility.

## 6. GHRS–SCALE interface: proof obligations

Pathway values may be supplied as diagnostics to a separate GHRS–SCALE adapter. A possible analytical obligation is

\\[
|P_{HHH}|\\leq \\eta_H\\nu D_{2,H}+r_H(t)E_1.
\\]

Such an inequality is **not** implied by the triad partition. It requires an independent proof with explicit hypotheses and constants. The same applies to any low/high mixed-pathway bound. A finite set of numerical tests can falsify a proposed bound in tested cases, but cannot establish it for all solutions.

Only after independently justified bounds are supplied may one combine them into a conditional enstrophy estimate. The module currently makes no global-regularity claim.

## 7. Verification obligations for this package

1. Hermitian reality and incompressibility residuals satisfy configured tolerances.
2. Physical-space stretching production agrees with the complete Fourier triad sum within a declared floating-point tolerance.
3. The eight pathway sums add to the complete triad sum for multiple fields, cutoffs and resolutions.
4. Changing representation metadata is traceable and never automatically labelled admissible.
5. Nyquist-mode handling is specified before occupied even-grid Nyquist modes are accepted as validated inputs.

Passing these checks establishes numerical consistency for the tested finite-dimensional cases only.
