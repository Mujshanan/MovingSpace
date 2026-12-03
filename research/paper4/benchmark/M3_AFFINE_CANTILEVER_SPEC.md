# M3 — Affine FFD cantilever benchmark

Status: **diagnostic implementation**, not a validated continuous-time certificate.

## Scope

A fixed-reference-mesh, small-strain, plane-stress Q4 cantilever with affine FFD
`Phi(X,Y) = (a X, b Y)`, where `a=1+alpha > 0` and `b=1+beta > 0`.
Connectivity, interpolation, material tensor, thickness, and clamped boundary
conditions remain fixed. The parameter is fixed during each transient solve.

This benchmark deliberately separates (i) exact operator algebra, (ii) cell-wide
matrix bounds, (iii) trajectory-dependent residual bounds, and (iv) sampled
numerical diagnostics.

## Exact operator decomposition

For the engineering-strain convention
`[eps_xx, eps_yy, gamma_xy]^T`, write the reference-gradient strain operator as
`B(a,b) = a^{-1} Bx + b^{-1} By`, where Bx contains the X-derivative
contributions and By contains the Y-derivative contributions. With constant
plane-stress constitutive matrix D and affine determinant ab,

`K(a,b) = (b/a) Kx + (a/b) Ky + Kxy`,

where `Kx = integral Bx^T D Bx`, `Ky = integral By^T D By`, and
`Kxy = integral (Bx^T D By + By^T D Bx)`. These are assembled by 2x2
Gauss integration. The consistent mass matrix obeys `M(a,b)=ab Mr`.

For a rectangular parameter cell, extrema of `ab`, `b/a`, and `a/b`
occur at corners. The code computes the exact scalar coefficient deviations
`dJ`, `dcx`, and `dcy`; hence

`||Delta M|| <= dJ ||Mr||` and
`||Delta K|| <= dcx ||Kx|| + dcy ||Ky||`.

## Stability floors

The crude absolute floor `lambda_min(Kc)-||Delta K||` is retained only as a
diagnostic because it can be needlessly destructive for slender structures.
Instead, define

`etaK = dcx ||Kc^{-1/2} Kx Kc^{-1/2}||
      + dcy ||Kc^{-1/2} Ky Kc^{-1/2}||`.

If `etaK < 1`, then `K(theta) >= (1-etaK) Kc` throughout the cell, and
`kstar=(1-etaK) lambda_min(Kc)` is a valid lower floor. Since mass scales
exactly, `mstar=(jmin/jc) lambda_min(Mc)`.

The relative stiffness bound can still be conservative; a failed floor means
reject or subdivide the cell, not infer instability of the actual structures.

## Frozen-anchor residual envelope

For a fixed anchor trajectory `qr(t)`, the affine operator decomposition gives
a sharper residual envelope than a global matrix norm times `||qr||`:

`R(t) = ||rc(t)|| + dJ ||Mr qddr||`
`     + alphaR dJ ||Mr qdr||`
`     + betaR [dcx ||Kx qdr|| + dcy ||Ky qdr||]`
`     + dcx ||Kx qr|| + dcy ||Ky qr||.`

This is a cell-wide pointwise algebraic bound for the residual of the *same*
anchor trajectory, assuming the load vector is unchanged over the cell. A
parameter-dependent load requires an additional certified load-variation term.

## Numerical status and limitations

The included Newmark implementation and time-grid trapezoidal integration are
diagnostics. The sampled maxima of trajectory actions are not continuous-time
envelopes, and a time-grid residual integral is not by itself a rigorous
continuous-time enclosure. Therefore the code must not be described as proving
the M2 continuous-time theorem or a universal cell output guarantee.

The first experiment should establish:
1. exact operator decomposition against independent direct assembly;
2. validity of coefficient-based matrix perturbation bounds at random interior
   points;
3. validity of the pointwise residual action envelope at tested time nodes;
4. whether the relative coercivity floor remains positive;
5. certificate conservatism and whether the energy route is useful.

A failed or very loose certificate is a legitimate research outcome. Do not tune
the bound using the test-point errors.

## Reproducibility

Run from repository root:

```bash
python -m pip install -r research/paper4/benchmark/requirements-dev.txt
pytest -q research/paper4/benchmark/test_m3_affine_cantilever.py
python research/paper4/benchmark/run_m3_experiment.py
```

No experiment outputs are pre-populated. Record the actual environment and
generated results when the benchmark is run.
