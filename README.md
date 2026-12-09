# MovingSpace

**MovingSpace** is a Python research library for investigating directional sensitivity reliability in parameter-dependent Galerkin spaces, with a focus on geometry-driven structural mechanics.

> **Status: early research scaffold.** The installable package structure, scope, verification specification, and PEDAT-V04A analytical documentation are now on `main`. A finite-dimensional moving-Galerkin derivative oracle and moving-subspace kinematics tests are included. The theorem's software implementation, full moving-domain benchmark execution, estimator implementation, and certification remain pending.

## Research objective

A geometry/design parameter can change the mechanical operator, loads, support/lifting data, and the mechanical trial space at the same time. Accurate state solutions do not, by themselves, certify accurate directional sensitivities.

MovingSpace is intended to provide a solver-independent framework for representing these effects, checking exact sensitivity identities, and developing a posteriori sensitivity-error estimation and directional fidelity certification.

## Initial scope

The initial reference setting is linear, coercive variational mechanics with a fixed discretization level during each parameter differentiation. The framework explicitly distinguishes:
- geometry mapping and reference-domain pullback;
- parameter-dependent mechanical operators and loads;
- support constraints and affine lifting;
- parameter-dependent trial subspaces and their motion;
- state error and directional sensitivity error;
- heuristic estimators and mathematically certified bounds.

MovingSpace is **not** intended to be a general-purpose finite-element solver or a general-purpose structural optimizer. FEM integrations will be optional adapters after the mathematical interfaces are verified.

## Repository status

| Area | Status |
|---|---|
| Python package scaffold | Merged to `main` on 2026-12-09 |
| Research scope and architecture | Initial documentation on `main` |
| Verification specification | Initial documentation on `main` |
| Finite-dimensional moving-Galerkin derivative oracle | Initial test reference; not a full theorem implementation |
| Moving-subspace kinematics | Initial tests |
| PEDAT-V04A closure-based sensitivity-error theorem | Analytically documented; not formally Lean-verified |
| Moving-domain scalar-diffusion specialization | Analytically documented; numerical benchmark execution pending |
| A posteriori estimator and certification | Not yet implemented or validated |
| FEM adapters and structural benchmarks | Deferred |

The current tests verify declared finite-dimensional identities and package behavior. They do not establish the full PEDAT theorem implementation, a certified estimator, or physical structural validation.

## Installation

Python 3.11 or newer is required.

For a local development checkout:

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# Linux/macOS:
source .venv/bin/activate

python -m pip install -e ".[dev]"
python -m pytest
ruff check src/movingspace tests
```

To install the current package directly from the default branch:

```bash
python -m pip install "git+https://github.com/Mujshanan/MovingSpace.git@main"
```

## Project documents

- [Repository map and governance](docs/REPOSITORY_MAP.md)
- [Research scope](docs/RESEARCH_SCOPE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Verification specification](docs/VERIFICATION_SPECIFICATION.md)
- [PEDAT-V04A closure theorem and moving-domain specialization](docs/PEDAT_V04A_CLOSURE_THEOREM.md)

## Verification-first policy

Every mathematical feature must have documented assumptions, an independent reference calculation, and executable tests. The verification plan includes moving-subspace identities, support/lift kinematics, the fixed-space sensitivity proxy, finite-difference step-size sweeps, estimator bounds, directional ray-fidelity checks, and trial-space refinement.

A passing unit test is not a theorem. A theorem source is not compiler-verified until the pinned build and dependency audit pass. A numerical solver result is not a physical safety certificate.

## CAL integration boundary

CAL is maintained as a separate package/development stream in this repository, not as part of the `movingspace` Python distribution. Tessera currently consumes a pinned CAL external-assurance implementation through an optional dependency. Keep CAL's package version, API and licensing decision separate from MovingSpace's research package. CAL's licence decision remains pending; do not redistribute it until resolved.

## License and reuse

The repository is publicly visible, but no open-source license has been selected. Public visibility alone does not grant permission to redistribute, modify, or reuse the code.