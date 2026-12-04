# Theorem NS-VR-01A — Closed-form residual-to-error enclosure

## 1. Setting

Let Ω=(0,1)², 0≤t≤T≤1, ν>0, and α>0. Define

ψ=α exp(-t) sin²(πx) sin²(πy), u=(ψ_y,-ψ_x), p=0,

and manufacture f=u_t+(u·∇)u-νΔu. Then u is a smooth, divergence-free, no-slip solution. Let û=c u for real c.

Let V={v∈H¹₀(Ω)²: div v=0}, with ||v||_V=||∇v||₂. The unit-square Poincaré constant is C_P=1/(π√2). The vector-valued Ladyzhenskaya inequality is

||v||₄² ≤ √2 ||v||₂ ||∇v||₂.

A self-contained proof is given in Appendix A. Assume sufficient regularity for the weak error equation and energy testing; the manufactured fields are smooth.

## 2. Residual and energy estimate

Define

R(t;v)=(û_t-f,v)+ν(∇û,∇v)+((û·∇)û,v).

For e=u-û, exact incompressibility of both fields gives div e=0, so pressure vanishes in the error test. The convection difference is B(u,e)+B(e,û); B(u,e,e)=0 by exact incompressibility and the no-slip trace. Ladyzhenskaya and Young inequalities yield

d||e||₂²/dt ≤ (4/ν)||∇û||₂² ||e||₂² +(2/ν)||R||_{V'}².

Thus

||e(t)||₂² ≤ exp((4/ν)∫₀ᵗ||∇û||₂² ds) [ ||e(0)||₂² +(2/ν)∫₀ᵗ||R||_{V'}² ds ].

## 3. Strong residual majorant

For this smooth, divergence-free, no-slip field, integration by parts gives

r_str=û_t+(û·∇)û-νΔû-f,  R(t;v)=(r_str,v),

and ||R(t)||_{V'}≤C_P||r_str||₂.

Write u=e^{-t}U, P=-U-νΔU, and C=(U·∇)U. Then

r_str=(c-1)e^{-t}P+(c²-1)e^{-2t}C.

Exact spatial integration gives

- ||P||₂²=(π²α²/8)(96π⁴ν²-32π²ν+3);
- ||C||₂²=15π⁶α⁴/32;
- (P,C)=0 by reflection parity;
- ||∇U||₂²=2π⁴α²;
- ||U||₂²=3π²α²/8.

Consequently,

J_R(t)=∫₀ᵗ||r_str(s)||₂²ds

=((c-1)²π²α²/16)(96π⁴ν²-32π²ν+3)(1-e^{-2t})
 +(15(c²-1)²π⁶α⁴/128)(1-e^{-4t}).

Also

∫₀ᵗ||∇û||₂²ds=c²π⁴α²(1-e^{-2t}),
||e(0)||₂²=(3/8)(c-1)²α²π²,

and ∫₀ᵗ||R(s)||_{V'}²ds≤J_R(t)/(2π²).

## 4. Enclosure theorem

For every t∈[0,T],

||u(t)-û(t)||₂² ≤ exp((4c²π⁴α²/ν)(1-e^{-2t}))
 [ (3/8)(c-1)²α²π² + J_R(t)/(νπ²) ].

The exact error is

E_exact(t)=(3/8)(c-1)²α²π²e^{-2t}.

This is a finite-time enclosure for this smooth manufactured 2D family, not a 3D regularity result, a general black-box solver theorem, or a finite-element residual reconstruction theorem.

## 5. Computer arithmetic contract

The evaluator uses rational interval endpoints. It encloses π by Machin's formula and alternating arctangent series; exp(-x) by alternating Taylor bounds, argument halving, and squaring; and positive exponentials by reciprocal intervals. The final containment test compares rational endpoints exactly: the upper endpoint of the exact-error interval must not exceed the lower endpoint of the computed enclosure interval.

This verifies arithmetic evaluation of the closed-form benchmark. It does not verify arbitrary externally supplied field data or the PDE hypotheses; those remain separate verifier obligations.

## Appendix A. Ladyzhenskaya constant

For scalar v∈C_c^∞(Ω), extend by zero to R². The fundamental theorem of calculus gives

|v(x,y)|² ≤ 2∫_R |v(s,y)v_x(s,y)| ds = A(y),

and

|v(x,y)|² ≤ 2∫_R |v(x,t)v_y(x,t)| dt = B(x).

Multiplying and integrating,

||v||₄⁴ ≤ 4(∫|v v_x|)(∫|v v_y|)
 ≤4||v||₂²||v_x||₂||v_y||₂
 ≤2||v||₂²||∇v||₂².

Density extends this to scalar H¹₀(Ω). For vector v=(v₁,v₂),

||v||₄²=||v₁²+v₂²||₂≤||v₁||₄²+||v₂||₄²
 ≤√2 Σᵢ ||vᵢ||₂||∇vᵢ||₂
 ≤√2 ||v||₂||∇v||₂.

Thus C_L=√2 is valid for the Euclidean vector norm and Frobenius gradient norm used above.
