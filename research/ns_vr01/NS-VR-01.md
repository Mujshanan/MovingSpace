# NS-VR-01 — 2D Navier–Stokes Residual-Enclosure Benchmark

## Purpose
A controlled, smooth, manufactured 2D Navier–Stokes benchmark for the direct continuous dual-residual majorant and its closed-form finite-time error enclosure. It is not a general black-box solver certificate.

## PDE
Ω=(0,1)², 0≤t≤T≤1, ν>0. Set ψ=α exp(-t)sin²(πx)sin²(πy), u=(ψ_y,-ψ_x), p=0, and f=u_t+(u·∇)u-νΔu. Let û=cu. Then u is smooth, divergence-free, and no-slip; E_exact(t)=(3/8)(c-1)²α²π²exp(-2t).

## Functional setting
V={v∈H¹₀(Ω)²:div v=0}, ||v||_V=||∇v||₂. C_P=1/(π√2). The vector Ladyzhenskaya inequality is proved with C_L=√2: ||v||₄²≤√2||v||₂||∇v||₂.

The weak residual energy estimate is
||e(t)||₂²≤exp((4/ν)∫₀ᵗ||∇û||₂²ds)[E₀+(2/ν)∫₀ᵗ||R||_{V'}²ds].

## Exact residual identities
For this smooth divergence-free no-slip family, ||R||_{V'}≤C_P||r_str||₂, where r_str=û_t+(û·∇)û-νΔû-f. Write u=e^{-t}U, P=-U-νΔU, C=(U·∇)U. Then r_str=(c-1)e^{-t}P+(c²-1)e^{-2t}C.

||P||₂²=(π²α²/8)(96π⁴ν²-32π²ν+3), ||C||₂²=15π⁶α⁴/32, (P,C)=0, ||∇U||₂²=2π⁴α², ||U||₂²=3π²α²/8.

J_R(t)=((c-1)²π²α²/16)(96π⁴ν²-32π²ν+3)(1-e^{-2t})+(15(c²-1)²π⁶α⁴/128)(1-e^{-4t}).
I_G(t)=c²π⁴α²(1-e^{-2t}); E₀=(3/8)(c-1)²α²π²; ∫||R||²≤J_R/(2π²).

## Theorem NS-VR-01A
||u(t)-û(t)||₂²≤exp((4c²π⁴α²/ν)(1-e^{-2t}))[(3/8)(c-1)²α²π²+J_R(t)/(νπ²)].

## Independent symbolic audit
`symbolic_audit.py` uses SymPy to independently check divergence, all boundary traces, and the five spatial integral identities. This is a development/test audit; the runtime interval evaluator does not depend on SymPy.

## Validated arithmetic
The runtime evaluator uses exact rational intervals. Machin's identity and alternating arctangent series enclose π; alternating Taylor bounds enclose exp(-x); argument halving/squaring cover x∈[0,4]; reciprocal intervals enclose positive exponentials. Containment is checked by exact rational comparison, not rounded display values.

## Benchmark
α=1/1000, ν=1/100, c=21/20, T=1. Exact squared error ≈1.252224100363825802e-9; theorem upper bound ≈2.050788988662117957e-8. Exact rational interval containment passes.

## Scope
Smooth manufactured 2D family only. No arbitrary black-box solver certification, general FEM residual reconstruction, 3D regularity, or model-discrepancy bound.
