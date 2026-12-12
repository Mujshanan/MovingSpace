# PEDAT-V04A Lean formalization plan

**Status:** proof-obligation specification only. This document does not claim that the complete theorem has been formalized or compiler-verified.

## 1. Target theorem

Let `(V, b₀)` be a real Hilbert space. Let `V̂ₕ ⊆ V` be a linear subspace, not assumed closed, and let `W = closure(V̂ₕ)`. Let `Π̄ : V → W` be the `b₀)-orthogonal projection. For
`e(t) = ŷₕ(t) - ŷ(t)`, the target is

```text
‖ė(0)‖₍b₀₎ ≤ sqrt(β² δ₀,V² + δ̄₁²)
δ₀,V = |e(0)|₍ΩV₎
δ̄₁   = ‖(I - Π̄) ẏ(0)‖₍b₀₎
```

The Lean theorem must be stated for the closure `W`, not silently replace `V̂ₕ` by a closed or finite-dimensional space.

## 2. Exact assumptions to encode

- **A1 — operator differentiability.** The bounded bilinear-form path `b̂ₜ` is differentiable at zero in operator norm, with `b̂₀ = b₀` and derivative `b′₀`. This supplies a bounded bilinear derivative and the continuity needed for the second-slot closure extension.
- **A2 — strong solution differentiability.** Both `ŷ(t)` and `ŷₕ(t)` are strongly differentiable in `V` at zero.
- **A3 — localized derivative bound.** For every `u ∈ V` and `vₕ ∈ V̂ₕ`,
  `|b′₀(u,vₕ)| ≤ β |u|₍ΩV₎ ‖vₕ‖₍b₀₎`, with `β ≥ 0`. The second-slot continuity must be explicit in the formal interface or derived from A1; it must not be assumed without recording its source.
- **A4-c — exact Galerkin orthogonality.** For every `t` in a neighborhood of zero and every `vₕ ∈ V̂ₕ`,
  `b̂ₜ(e(t),vₕ)=0`.

## 3. Required proof sequence

1. **Derivative-form boundedness.** Derive boundedness/continuity of `b′₀` from operator-norm differentiability in A1.
2. **Closure extension.** By density of `V̂ₕ` in `W` and continuity in the test argument, extend A3 and A4-c from `V̂ₕ` to every `w ∈ W`.
3. **Differentiate orthogonality.** Differentiate the extended identity at zero to obtain
   `b₀(ė(0), w) = -b′₀(e(0), w)` for every `w ∈ W`.
4. **Trial derivative lies in the closure.** For nonzero small `t`, the difference quotient
   `(ŷₕ(t)-ŷₕ(0))/t` lies in `V̂ₕ ⊆ W`. A2 and closedness of `W` imply `ẏₕ(0) ∈ W`.
5. **Projection decomposition.** Set
   `p = Π̄ ė(0)` and `q = (I-Π̄)ė(0)`. Orthogonal projection gives `p ⟂ q`. Step 4 and `ė=ẏₕ-ẏ` give
   `q = -(I-Π̄)ẏ(0)`, hence `‖q‖ = δ̄₁`.
6. **Projected component estimate.** Test the differentiated orthogonality identity with `w=p`. Projection orthogonality gives
   `‖p‖² = -b′₀(e(0),p) ≤ β δ₀,V ‖p‖`.
   Handle `p=0` separately; otherwise divide by `‖p‖` to obtain `‖p‖ ≤ βδ₀,V`.
7. **Pythagorean aggregation.** Combine `p ⟂ q`, the two component estimates, and nonnegative scalar bounds to obtain the target root-sum-square inequality.

## 4. Lean module boundaries

The existing `formal/MovingSpaceFormal.lean` proves only Step 7 as a generic orthogonal-component lemma. It must remain accurately described as the terminal aggregation lemma.

The complete development should separate:

- `HilbertProjection.lean`: closed-subspace projection facts and orthogonal decomposition;
- `BilinearPath.lean`: operator-norm differentiability and bounded derivative-form facts;
- `ClosureExtension.lean`: density/continuity extension lemmas;
- `PEDATV04A.lean`: A1–A4-c, derivative identity, trial-derivative closure, component estimates, and final theorem.

Module names are proposed; confirm Mathlib APIs and compile each lemma before depending on it. Do not introduce `axiom`, `sorry`, `admit`, or a theorem whose hypotheses merely rename the desired component conclusions while presenting it as the full PEDAT proof.

## 5. Formalization boundary and evidence policy

- A Lean proof of the abstract theorem establishes the theorem under its encoded assumptions. It does not establish that a particular PDE/FEM implementation satisfies those assumptions.
- The moving-domain pullback, coefficient regularity, support condition for the localized bound, and exact transport of the trial space are a separate specialization layer.
- The P1 benchmark and finite-difference sweeps are diagnostics. They are not rigorous enclosures and do not discharge A1–A4-c.
- Numerical values for `β`, `δ₀,V`, and `δ̄₁` can be called certified inputs only when each is accompanied by a justified upper enclosure including relevant quadrature, geometry/coefficient representation, algebraic solver, and rounding errors.
- No arbitrary remeshing or dimension-changing trial spaces are covered by A4-c.

## 6. Acceptance criteria

- The complete theorem compiles with the pinned Lean/Mathlib toolchain.
- No unfinished proof markers or new axioms.
- A1–A4-c appear as explicit hypotheses with the meanings above.
- The closure-extension and `ẏₕ(0) ∈ W` arguments are proved, not assumed away.
- The final theorem derives both component estimates and the root-sum-square bound.
- CI records the exact Lean version and successful build.
