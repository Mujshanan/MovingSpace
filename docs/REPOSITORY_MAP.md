# MovingSpace repository map and governance

**Decision date:** 2026-12-09

## Repository identity

MovingSpace remains a Python research library for moving-space structural sensitivity analysis: parameter-dependent Galerkin spaces, geometry/support motion, sensitivity identities, a posteriori sensitivity-error estimation, and verification-oriented structural mechanics research.

It is not a general-purpose FEM solver, structural optimizer, or umbrella repository for every research manuscript.

## Default-branch baseline

The PEDAT research scaffold was integrated into `main` through PR #2 on 2026-12-09. The default branch now contains:
- the installable `movingspace` package in `src/movingspace/`;
- package metadata and development dependencies;
- initial finite-dimensional moving-Galerkin directional and moving-subspace kinematics tests;
- research-scope, architecture, verification-specification and PEDAT-V04A documentation;
- Python 3.11/3.12 package CI.

The package CI lint gate covers `src/movingspace` and `tests`. Legacy ICITECH A1 benchmark lint findings are tracked separately in [issue #51](https://github.com/Mujshanan/MovingSpace/issues/51); the scoped package lint gate does not imply that those benchmark scripts are lint-clean.

## Research evidence status

| Area | Status |
|---|---|
| Package scaffold/import | IMPLEMENTED; merged to `main` |
| Finite-dimensional directional derivative oracle | Initial test reference |
| Moving-subspace kinematics | Initial tests |
| PEDAT-V04A closure-based sensitivity-error theorem | Analytically documented; not formally Lean-verified |
| Moving-domain scalar-diffusion specialization | Analytically documented; numerical benchmark pending |
| A posteriori estimator/certification | Not implemented or validated |
| FEM adapters/structural benchmarks | Deferred |

A passing unit test is not a theorem. A theorem document is not a formally verified Lean proof. A numerical solver result is not a physical safety certificate.

## Target layout

```text
MovingSpace/
├── src/movingspace/
├── tests/
├── docs/
│   ├── architecture/
│   ├── theory/
│   ├── verification/
│   └── benchmarks/
├── benchmarks/
├── formal/movingspace/
└── research/<separate-stream-staging>/
```

This is a target layout, not an instruction to move all existing files immediately. Every migration requires a focused PR, preservation of history/provenance, updated references and tests.

## CAL boundary

CAL (Certified Automation Loop) is a separate package/development stream in this repository, not part of the `movingspace` Python distribution.

Tessera's optional integration pins CAL 0.10.0 at commit `466d234358b5191636ee3a7625cbd2ec0891e88b`, which contains the `cal.external_assurance` protocol required by Tessera. The later CAL 0.19.0 commit does not contain that module and is not a compatible substitute for this integration.

Responsibility split:
- MovingSpace: mathematical sensitivity and moving-space research.
- CAL: domain-independent execution governance and evidence contracts.
- Tessera: structural project workflows, solver execution, optimization and engineering review records.

CAL's licence decision remains pending. Do not redistribute CAL or its optional Tessera dependency until licensing is resolved. Do not merge CAL source into `src/movingspace/`.

## Research-stream boundaries

| Stream | Treatment |
|---|---|
| PEDAT, ALE and moving-Galerkin sensitivity | Core MovingSpace scope |
| Benchmarks directly exercising MovingSpace | Keep under `benchmarks/` with reproducibility manifests |
| Dual-cage FFD / geometry-mechanics | Adjacent research; integrate only through a justified stable API |
| CBSM / concrete NDT / local strength calibration | Separate material-measurement stream; do not merge its formal core or datasets into the package |
| Paper 4 and retrofit decision research | Separate manuscript/workspace; MovingSpace may be a pinned dependency |
| CRT, GACF-DC, GHRS, CSSG and topology-repair experiments | Isolated research streams unless a specific reusable dependency is demonstrated |
| Lean formalization | Separate formal-verification stream; link exact toolchain and build evidence |

Raw datasets should normally live in a separate data repository or versioned archive. Preserve source/version, licence, checksums and reproducible transformations. Do not commit private project data or restricted files.

## Branch and PR policy

Use focused branches:
- `feature/<area>-<short-name>`
- `fix/<area>-<short-name>`
- `formal/<area>-<short-name>`
- `benchmark/<id>-<short-name>`
- `research/<stream>-<short-name>`
- `chore/<short-name>`

Each PR must state scope/non-goals, changed files, exact tests/commands, CI environment, evidence status/limitations, and dataset provenance/licensing where relevant. Do not merge PRs merely to reduce the open-PR count. Close a superseded PR only after verifying that no unique content is lost.

## Release gates

Do not tag a research release until:
1. package installation and tests pass on pinned Python versions;
2. public APIs and mathematical scope are documented;
3. core benchmark outputs are reproducible from clean inputs;
4. formal claims are linked to exact Lean build/axiom reports;
5. dataset provenance/licensing is recorded;
6. no open PR silently changes package scope.

## Consolidation sequence

1. **Completed:** merge the PEDAT package foundation through PR #2.
2. Integrate this repository map without replacing the package README.
3. Reconcile remaining research branches by stream, preserving their history.
4. Keep CAL independently versioned and resolve its licence before distribution.
5. Add only verified, reusable functionality to the MovingSpace package.
6. Archive or remove superseded paths only through reviewed PRs after references and tests are updated.

This document does not move or delete source files, merge unrelated research PRs, change branch protection or change the repository licence.