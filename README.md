# MovingSpace

**MovingSpace** is a Python research library for investigating directional sensitivity reliability in parameter-dependent Galerkin spaces, with a focus on geometry-driven structural mechanics.

> **Status: early research scaffold.** The package structure, scope, and verification plan are established. A first finite-dimensional moving-Galerkin derivative oracle is included in the test suite. The PEDAT-V04A closure-based sensitivity-error theorem is documented analytically; its software implementation, benchmark execution, and estimator certification remain pending.

## Research objective

A geometry/design parameter can change the mechanical operator, loads, support/lifting data, and the mechanical trial space at the same time. Accurate state solutions do not, by themselves, certify accurate directional sensitivities.

MovingSpace is intended to provide a solver-independent framework for representing these effects, checking exact sensitivity identities, and developing a posteriori sensitivity-error estimation and directional fidelity certification.

## Initial scope

The initial reference setting is linear, coercive variational mechanics with a fixed discretization level during each parameter differentiation. The framework will explicitly distinguish:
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
| Python package scaffold | Initial; under review in PR #2 |
| Research scope and architecture | Drafted |
| Verification specification | Drafted |
| Finite-dimensional moving-Galerkin derivative oracle | Initial test reference |
| PEDAT-V04A closure-based sensitivity-error theorem | Analytically documented; software implementation pending |
| Moving-domain scalar-diffusion specialization | Analytically documented; numerical benchmark pending |
| A posteriori estimator and certification | Not yet implemented or validated |
| FEM adapters and benchmarks | Deferred |

## Installation

Python 3.11 or newer is required.

Install the current review branch (not yet merged to `main`):

```bash
python -m pip install "git+https://github.com/Mujshanan/MovingSpace.git@research/pedat-v04a-closure-theorem"
```

For development and verification tools:

```bash
python -m pip install "movingspace[dev] @ git+https://github.com/Mujshanan/MovingSpace.git@research/pedat-v04a-closure-theorem"
```

Then import the package:

```python
import movingspace
print(movingspace.__version__)
```

For a local development checkout:

```bash
python -m venv .venv
# Windows:
 .venv\\Scripts\\activate
# Linux/macOS:
source .venv/bin/activate

python -m pip install -e ".[dev]"
python scripts/verify.py
```

## Project documents

- [Repository map and governance](docs/REPOSITORY_MAP.md)
- [Detailed research development roadmap (2026-12-09)](docs/DETAILED_DEVELOPMENT_ROADMAP_2026-12-09.md)

- [Research scope](docs/RESEARCH_SCOPE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Verification specification](docs/VERIFICATION_SPECIFICATION.md)
- [PEDAT-V04A closure theorem and moving-domain specialization](docs/PEDAT_V04A_CLOSURE_THEOREM.md)

## Python execution and verification

The repository has one authoritative Python implementation and one canonical verification command. After installing `movingspace[dev]`, run `python scripts/verify.py` locally. The same command is used by GitHub Actions on Python 3.11 and 3.12. See [Python execution and verification contract](docs/PYTHON_EXECUTION_AND_VERIFICATION.md) for runtime responsibilities and certification limits.

## Verification-first policy

Every mathematical feature must have documented assumptions, an independent reference calculation, and executable tests. The verification plan includes moving-subspace identities, support/lift kinematics, the fixed-space sensitivity proxy, finite-difference step-size sweeps, estimator bounds, directional ray-fidelity checks, and trial-space refinement.

The current algebraic tests are reference checks for the differentiated discrete Galerkin equations. They are not yet verification of the full research theorems or any certified estimator. The PEDAT theorem is a mathematical result under explicit assumptions; it does not mean that its benchmark, software implementation, or estimators have passed verification.

## License and reuse

The repository is publicly visible, but no open-source license has been selected. Public visibility alone does not grant permission to redistribute, modify, or reuse the code. A license will be added after the project’s licensing terms are decided.