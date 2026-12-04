# NS-VR-01 — 2D Navier–Stokes Residual-Enclosure Benchmark

## Purpose
A controlled, smooth, manufactured 2D Navier–Stokes benchmark for the direct continuous dual-residual majorant and its closed-form finite-time error enclosure. It is not a general black-box solver certificate.

## PDE and manufactured solution
On Ω=(0,1)², 0≤t≤T≤1, ν>0, set
ψ=α exp(-t) sin²(πx) sin²(πy), u=(ψ_y,-ψ_x), p=0,
and manufacture f=u_t+(u·∇)u-νΔu. Then u is smooth, exactly divergence-free, and no-slip. The approximate output is û=c u.

The exact squared error is
E_exact(t)=(3/8)(c-1)² α² π² exp(-2t).

## Functional setting and energy estimate
V={v∈H¹₀(Ω)²: div v=0}, with ||v||_V=||∇v||₂. The unit-square Poincaré constant is C_P=1/(π√2). The vector-valued Ladyzhenskaya inequality is proved with C_L=√2:
||v||₄² ≤ √2 ||v||₂ ||∇v||₂.

For weak residual R(t;v)=(û_t-f,v)+ν(∇û,∇v)+((û·∇)û,v), the error satisfies
||e(t)||₂² ≤ exp((4/ν)∫₀ᵗ||∇û||₂² ds) [E₀+(2/ν)∫₀ᵗ||R(s)||_{V'}² ds].
The proof uses exact incompressibility of both fields for pressure cancellation, B(u,e,e)=0, Ladyzhenskaya, Young, and Grönwall. It assumes sufficient regularity for the weak energy identity; the manufactured fields are smooth.

## Strong residual and exact integrals
For this smooth divergence-free no-slip family, integration by parts gives R(t;v)=(r_str,v) and ||R(t)||_{V'}≤C_P||r_str||₂, where
r_str=û_t+(û·∇)û-νΔû-f.

Write u=e^{-t}U, P=-U-νΔU, C=(U·∇)U. Then
r_str=(c-1)e^{-t}P+(c²-1)e^{-2t}C.

Exact spatial identities:
- ||P||₂²=(π²α²/8)(96π⁴ν²-32π²ν+3);
- ||C||₂²=15π⁶α⁴/32;
- (P,C)=0 by reflection parity;
- ||∇U||₂²=2π⁴α²;
- ||U||₂²=3π²α²/8.

Thus
J_R(t)=∫₀ᵗ||r_str(s)||₂²ds
=((c-1)²π²α²/16)(96π⁴ν²-32π²ν+3)(1-e^{-2t})
 +(15(c²-1)²π⁶α⁴/128)(1-e^{-4t}).

Also I_G(t)=c²π⁴α²(1-e^{-2t}), E₀=(3/8)(c-1)²α²π², and ∫₀ᵗ||R(s)||_{V'}²ds≤J_R(t)/(2π²).

## Theorem NS-VR-01A
For every t∈[0,T],
||u(t)-û(t)||₂² ≤ exp((4c²π⁴α²/ν)(1-e^{-2t}))
[ (3/8)(c-1)²α²π² + J_R(t)/(νπ²) ].
See NS-VR-01A.md for the consolidated theorem, proof, and self-contained Ladyzhenskaya derivation.

## Validated arithmetic
validated.py uses exact rational intervals:
- Machin's identity and alternating arctangent series enclose π.
- Alternating Taylor bounds enclose exp(-x) on [0,2]; argument halving and squaring cover [0,4].
- Reciprocal intervals enclose positive exponentials.
- All formula operations and the final exact-error containment comparison use fractions.Fraction endpoints.

Decimal output is presentation only. The test compares the upper endpoint of the exact-error interval against the lower endpoint of the enclosure interval.

## Benchmark parameters and result
α=1/1000, ν=1/100, c=21/20, T=1.
The rational-interval evaluator reports approximately:
- J_R(1)=1.037035763465739396e-9;
- I_R(1)=5.253684551689206838e-11;
- I_G(1)=9.285939003027693710e-5;
- E_exact(1)=1.252224100363825802e-9;
- theorem enclosure=2.050788988662117957e-8.

The exact rational interval comparison passes. Displayed decimal values are rounded and are not the underlying interval objects.

## Scope and non-claims
This is an analytical and rational-interval benchmark for one smooth manufactured 2D family. It does not certify arbitrary black-box solver outputs, discontinuous finite-element fields, 3D regularity, or model discrepancy. It does not independently verify arbitrary field input data; those are separate research obligations.
