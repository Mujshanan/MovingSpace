# MS-FORMAL-010: Analytic derivation contract for moving projections

## Purpose

Specify the analytic obligations needed to derive the differentiated projection identities from differentiable paths. This is a proof-obligation document, not a Lean proof.

## Setting

Let H be a real Banach space (a real Hilbert space when orthogonal projections are interpreted). Let P : I → L(H,H) be differentiable in operator norm at t₀, and u : I → H be strongly differentiable at t₀. Assume P(t)²=P(t) and u(t)=P(t)u(t) throughout a neighborhood of t₀.

Write P₀=P(t₀), Ṗ₀=P′(t₀), u₀=u(t₀), and u̇₀=u′(t₀).

## Required analytic lemmas

### A. Composition rule

The composition map m(A,B)=A∘B from L(H,H)×L(H,H) to L(H,H) is continuous bilinear, with derivative Dm(A,B)(A₁,B₁)=A₁B+AB₁. Therefore (P²)′(t₀)=Ṗ₀P₀+P₀Ṗ₀. Differentiating idempotence gives:

    Ṗ₀P₀ + P₀Ṗ₀ = Ṗ₀.

### B. Operator application rule

The application map a(A,v)=Av from L(H,H)×H to H is continuous bilinear, with derivative Da(A,v)(A₁,v₁)=A₁v+Av₁. Therefore:

    (P(t)u(t))′ at t₀ = Ṗ₀u₀ + P₀u̇₀.

Differentiating u(t)=P(t)u(t) gives:

    u̇₀ = Ṗ₀u₀ + P₀u̇₀,
    (I-P₀)u̇₀ = Ṗ₀u₀.

### C. Range-to-kernel consequence

If P₀u₀=u₀, differentiated idempotence gives P₀Ṗ₀u₀=0. Thus the velocity Ṗ₀u₀ belongs to ker(P₀). For an orthogonal projection on a Hilbert space, ker(P₀)=Ran(P₀)⊥.

## Lean implementation sequence

1. Confirm the Mathlib version pinned by lean-toolchain and lake-manifest.json.
2. Locate the continuous-bilinear-map API for composition of continuous linear maps and continuous-linear-map application.
3. Prove both derivative rules as small reusable lemmas using the pinned Mathlib API.
4. Specialize the rules to HasDerivAt paths and derive the two differentiated equations.
5. Connect those derived equations to MovingSpaceFormal.moving_projection_normal_velocity.
6. Add a finite-dimensional matrix/operator example with both nonzero and zero normal velocity.

## Failure checks and scope

- Differentiability of P must be in operator norm, not merely pointwise for each fixed vector, unless a separate theorem justifies the weaker topology.
- Differentiability of u is strong differentiability in H.
- The identities u(t)=P(t)u(t) and P(t)²=P(t) must hold on a neighborhood of t₀ (or an explicitly justified one-sided domain).
- The conclusion does not assert u′(t₀) belongs to Ran(P₀).
- Differentiating self-adjointness for orthogonal projections additionally yields Ṗ₀*=Ṗ₀. This can support a later block-structure theorem but is not needed for normal velocity.
- No numerical approximation, moving-mesh regularity, PDE pullback, or finite-element transport theorem is established here.

## Acceptance criteria

- Both derivative rules are proved using Mathlib differentiability APIs.
- The differentiated equations are derived, not passed as hypotheses.
- The theorem typechecks with the pinned toolchain.
- CI runs the full formal target.
- The existing algebraic theorem is retained as a downstream corollary.

Until these criteria pass, PR #66 remains an algebraic specification layer and must not be described as a completed analytic derivation.