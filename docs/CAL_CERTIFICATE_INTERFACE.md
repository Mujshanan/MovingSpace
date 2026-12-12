# MovingSpace–CAL Certificate Interface

**Status:** research interface proposal. This document does not claim that PEDAT-V04A is formally verified or that its estimator is implemented.

## Purpose

MovingSpace develops the mathematical sensitivity result and produces explicitly identified numerical witnesses. CAL validates whether those witnesses satisfy a versioned evidence contract. CAL does not replace the mathematical analysis or FEM solver.

The first bridge target is PEDAT-V04A-CLOSURE-001:

\[
\|\dot e\|_V \leq
\sqrt{\beta^2\delta_{0,V}^2+\bar\delta_1^2}.
\]

## MovingSpace obligations

For every proposed certificate, MovingSpace must expose:

1. The theorem identifier and version.
2. The Hilbert space, norm, reference parameter, and parameter direction.
3. The trial-space identity and closure convention.
4. The status and supporting evidence for A1, A2, A3, A4c, and closure extension.
5. The numerical values and units for beta, localized state error, orthogonal derivative component, and resulting sensitivity bound.
6. The method used to establish each upper bound: analytic, interval, validated numerical, or heuristic.
7. Problem, geometry, discretization, source, and environment identities.
8. Independent checks and their limitations.

A heuristic quantity must be labelled indicative. It must not be emitted as a certified upper bound.

## Mathematical separation

Keep these objects distinct:

- exact theorem premises;
- computed approximations to mathematical quantities;
- rigorous upper enclosures of those quantities;
- the theorem-derived sensitivity-error upper bound;
- independent numerical diagnostics.

A finite-difference sweep is a diagnostic, not a proof of the derivative or a certified error enclosure. A small solver residual alone does not establish Galerkin orthogonality or a reliable error bound.

## CAL kernel boundary

CAL validates schema, premise status, evidence method, numeric validity, canonical digests, and conservative arithmetic. It returns PASS, FAIL, or ABSTAIN for certificate validation. ABSTAIN is mandatory when a required premise or bound cannot be justified.

Lean proofs establish abstract mathematical implications. They do not establish that a particular mesh, geometry, physical model, or floating-point witness satisfies the premises. Python/Rust agreement establishes implementation conformance only for the tested contract and vectors.

## Current research status

- PEDAT-V04A closure theorem: analytically documented under explicit assumptions.
- Moving-domain scalar-diffusion specialization: derived analytically.
- Finite-dimensional moving-Galerkin and moving-subspace numerical oracles: initial tests documented in the repository.
- PEDAT-V04A Lean formalization: pending.
- Certified estimator implementation and benchmark validation: pending.
- CAL bridge contract: proposed in [Mujshanan/CAL PR #13](https://github.com/Mujshanan/CAL/pull/13).

## Acceptance boundary

MovingSpace may label an output CERTIFIED only when every required theorem premise is established, every supplied quantity is a justified upper bound, arithmetic enclosure is conservative, and the exact certificate contract version is satisfied. Otherwise output INDICATIVE or INCOMPLETE and let CAL abstain from certification.
