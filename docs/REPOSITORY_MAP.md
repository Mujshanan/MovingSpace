# MovingSpace repository map and governance

**Decision date:** 2026-12-09  
**Purpose:** keep the MovingSpace research package coherent while preserving adjacent research and CAL work without silently absorbing them into the package.

## 1. Repository identity

The repository name remains **MovingSpace**. Its primary identity is a Python research library for moving-space structural sensitivity analysis: parameter-dependent Galerkin spaces, geometry/support motion, sensitivity identities, a posteriori sensitivity-error estimation, and verification-oriented structural mechanics research.

MovingSpace is not a general-purpose finite-element solver, a general-purpose structural optimizer, or an umbrella home for every structural research manuscript.

## 2. Current default-branch baseline

The PEDAT research scaffold was integrated into `main` through PR #2 on 2026-12-09.

The current default-branch baseline includes:
- the installable `movingspace` package under `src/movingspace/`;
- package metadata and development dependencies in `pyproject.toml`;
- initial tests for finite-dimensional moving-Galerkin directional identities and moving-subspace kinematics;
- research-scope, architecture, verification-specification and PEDAT-V04A documentation;
- CI on Python 3.11 and 3.12.

The package CI lint gate is intentionally scoped to `src/movingspace` and `tests`. Existing ICITECH A1 benchmark scripts have separate lint debt tracked in [issue #51](https://github.com/Mujshanan/MovingSpace/issues/51). This scope separation does not imply that the legacy benchmark scripts are lint-clean or fully validated.

### Research evidence status

| Area | Status |
|---|---|
| Package scaffold and import | IMPLEMENTED; merged to `main` |
| Finite-dimensional directional derivative oracle | IMPLEMENTED as an initial test reference |
| Moving-subspace kinematics tests | IMPLEMENTED as initial tests |
| PEDAT-V04A closure-based sensitivity-error theorem | ANALYTICALLY DOCUMENTED; not formally Lean-verified |
| Moving-domain scalar-diffusion specialization | ANALYTICALLY DOCUMENTED; numerical benchmark execution pending |
| A posteriori estimator and certification | OPEN; not implemented or validated |
| FEM adapters and structural benchmarks | DEFERRED |

A passing unit test is not a theorem. A theorem document is not a formally verified Lean proof. A numerical solver result is not a physical safety certificate.

## 3. Target default-branch layout

The default branch should contain only the MovingSpace package, its tests, core theory/architecture documents, and reproducible benchmarks that directly exercise its public interfaces.

A target layout is:

```text
MovingSpace/
├── README.md
├── pyproject.toml
├── src/
│   └── movingspace/
├── tests/
│   ├── unit/
│   ├── property/
│   └── integration/
├── docs/
│   ├── architecture/
│   ├── theory/
│   ├── verification/
│   ├── benchmarks/
│   └── REPOSITORY_MAP.md
├── benchmarks/
│   └── <benchmark-id>/
│       ├── README.md
│       ├── config/
│       ├── scripts/
│       └── results/
├── formal/
│   └── movingspace/
└── research/
    └── <separate-stream-staging>/
```

This is a target, not an instruction to move all existing files immediately. Migrations require a focused PR, source/history preservation, updated references, tests and provenance.

## 4. CAL boundary

CAL (Certified Automation Loop) is a separate package and development stream within the MovingSpace repository, not part of the `movingspace` Python distribution.

Tessera's optional integration currently pins the CAL 0.10.0 source revision `466d234358b5191636ee3a7625cbd2ec0891e88b`, which contains the `cal.external_assurance` protocol required by Tessera. The later CAL 0.19.0 revision does not contain that module and is not a compatible substitute for this integration.

Keep these responsibilities separate:
- MovingSpace owns mathematical sensitivity and moving-space research.
- CAL owns domain-independent execution governance and evidence contracts.
- Tessera owns structural project workflows, solver execution, optimization and engineering review records.

CAL's licence decision remains pending. Do not redistribute the CAL package or its optional Tessera dependency until licensing is resolved. Do not merge CAL source into `src/movingspace/`.

## 5. Research-stream boundaries

| Stream | Relationship to MovingSpace | Repository treatment |
|---|---|---|
| Moving-space sensitivity, PEDAT, ALE and moving-Galerkin identities | Core | Keep in the MovingSpace package and its direct benchmarks |
| Structural sensitivity-fidelity benchmarks that exercise MovingSpace | Direct benchmark | Keep under `benchmarks/` with reproducibility manifests |
| Dual-cage FFD / geometry-mechanics research | Adjacent structural research | Integrate only through a stable, justified MovingSpace API |
| CBSM / concrete NDT / local strength calibration | Separate material-measurement research | Preserve separately; do not merge its formal core or datasets into the MovingSpace package |
| Paper 4 manuscript and retrofit decision research | Separate downstream manuscript | Keep in its research workspace/repository; MovingSpace may be a pinned computational dependency |
| CRT, GACF-DC, GHRS, CSSG and topology-repair experiments | Distinct research streams | Keep isolated unless a specific reusable MovingSpace dependency is demonstrated |
| Lean formalization | Formal verification stream | Keep separate from Python package claims; link exact toolchain and build evidence |

Raw datasets should normally live in a separate data repository or versioned archive. If a small, openly licensed dataset is mirrored, preserve immutable raw files, source/version, licence, checksums and reproducible transformations. Do not commit private project data or restricted files.

## 6. Branch and PR policy

Use branch prefixes:
- `feature/<area>-<short-name>` for package features;
- `fix/<area>-<short-name>` for focused corrections;
- `formal/<area>-<short-name>` for formal proof work;
- `benchmark/<id>-<short-name>` for reproducible benchmark additions;
- `research/<stream>-<short-name>` for isolated research staging;
- `chore/<short-name>` for repository governance and maintenance.

Each PR should include:
- exact scope and non-goals;
- changed-file inventory;
- tests and exact commands;
- CI status and pinned environment;
- evidence status and limitations;
- dataset provenance/licence/checksum where applicable;
- claim-to-artifact links for research claims.

Do not merge PRs merely to reduce the open-PR count. Avoid parallel PRs that independently add the same package scaffold. If a PR supersedes another, record the comparison and close the duplicate only after verifying that no unique content is lost.

## 7. CI and release policy

The package CI gate should test the supported Python matrix, install the package, run the package tests, and lint `src/movingspace` and `tests`.

Legacy benchmark linting is tracked separately until those scripts can be cleaned without changing their mathematics or assumptions. See issue #51.

Do not create a research-release tag until:
1. package installation and tests pass on pinned supported Python versions;
2. public APIs and mathematical scope are documented;
3. core benchmark outputs are reproducible from clean inputs;
4. formal claims are labelled correctly and linked to exact Lean build/axiom reports;
5. dataset provenance and licensing are recorded;
6. no open PR silently changes the package's scope.

## 8. Consolidation sequence

1. **Completed:** integrate the PEDAT research scaffold and package baseline through PR #2.
2. **In progress:** integrate this updated repository map and governance document without replacing the package README.
3. Reconcile the remaining research branches by stream; preserve branch history and do not merge unrelated experiments into the package.
4. Keep CAL independently versioned and resolve its licence before distribution.
5. Add only verified, reusable functionality to the MovingSpace package.
6. Archive or remove superseded paths only through reviewed PRs after references and tests are updated.

## 9. Non-actions

This repository map does not move or delete source files, merge unrelated research PRs, change branch protection, change the repository licence, or assert that open research branches are validated.