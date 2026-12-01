# CSSG audit baseline — update before repair

**Status:** Baseline assessment recorded; no mathematical repairs are represented as complete in this file.

Certified Stratified Spectral Geometry (CSSG) is being developed as a certificate-bearing framework for parameterized symmetric operator families. Its proposed core consists of a metric configuration space, symmetric stiffness/operator field, geometric/mechanical/numerical strata, conservative coercivity and Lipschitz certificates, a computable outward-rounded interpreter, and a logarithmic separation spectrum.

The following separation-spectrum formula is the working reconstruction to reconcile against the authoritative source, because some equations were missing from the pasted summary:

```math
M_geom(theta) = sup_{theta' in S_geom} C(theta,theta') d_Theta(theta,theta')
Sigma(theta) = log((kappa(theta)-m_safe)/M_geom(theta))
```

## Supported core
- Exact slack identity: lambda_min(K(theta))-m_safe = (kappa(theta)-m_safe)+delta_kappa(theta).
- Weyl's inequality gives the operator-excursion safety estimate when the Lipschitz certificate is valid.
- Restriction reduces the excursion and hence does not decrease the spectrum, under the positive finite excursion conditions.
- A uniform Lipschitz bound yields a certified mechanical safe-neighborhood radius.
- The one-dimensional sharpness example is valid under its exact certificate.
- The coercivity-slack and forward-preservation counterexamples are valid.

## Open gates before mathematical clearance
1. **Forgetful functor:** distinct certificate lifts over one base map imply the forgetful functor is not faithful if lifts are distinct morphism data. Choose a precise morphism identity convention.
2. **Theorem R:** pointwise Loewner comparison does not control operator differences. Add a separate operator-difference comparison hypothesis and derive the metric/chart factors.
3. **2D Theorem S:** the proposed non-constant Lipschitz certificate fails its defining inequality. Rebuild the example and recompute all eigenvalues, excursions, extrema, and sharpness claims.
4. **Product spectrum:** prove the product excursion for the chosen product metric; choose the active branch by the smaller margin.
5. **Category:** distinguish stratum-preserving from stratum-exact morphisms; prove identity and composition closure.
6. **Non-fullness:** provide a base map with no certificate lift; failure of reflection only rules out an exact lift.
7. **Decidability:** separate actual mechanical membership from interpreter acceptance; completeness needs enclosure convergence and explicit treatment of boundary points.
8. **Numerical reuse:** restore the exact problem-specific solution/reuse perturbation inequality and normalization.

## Work order
1. Record baseline (this file).
2. Repair the mathematical statements without overwriting the baseline.
3. Validate with symbolic derivations, numerical regression tests, and Lean formalization where the assumptions are explicit.

## Traceability
- Existing convexity formalization: https://github.com/Mujshanan/MovingSpace/tree/formal/certified-stratum-convexity
- Existing numerical cross-check: https://deepnote.com/workspace/data-analysis-f960-9f60727a-abd3-4352-8c55-d43ec3a60b5c/project/MovingSpace-Research-Backup-4b557865-3399-4250-8d3b-fb420d6e4496/notebook/Certified-Stratum-Convexity-numerical-cross-check-c908f92e5aa742a18777cc2999ef6263
- Related Notion umbrella record: GEI-01.
