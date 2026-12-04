# MovingSpace repository map and governance

**Decision date:** 2026-12-04  
**Purpose:** keep the MovingSpace software core coherent while preserving adjacent research work without silently treating it as part of the package.

## 1. Repository identity

The repository name remains **MovingSpace**. Its primary identity is the Python research library for moving-space structural sensitivity analysis. It should not become an undifferentiated monorepo for every mathematical, NDT, optimization, or rehabilitation manuscript.

The default branch should contain only:
- the installable MovingSpace package and its stable public interfaces;
- tests and CI for that package;
- core theory/architecture documentation;
- benchmark harnesses directly exercising MovingSpace functionality;
- provenance manifests for any directly relevant public benchmark data.

A manuscript may depend on MovingSpace without its entire manuscript, unrelated data, or separate formal development being placed in the core package.

## 2. Target directory layout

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
│       ├── lakefile.lean
│       ├── lean-toolchain
│       └── MovingSpace/
└── archive/
    └── superseded-prototypes/
```

Raw datasets should normally live in a separate data repository or a versioned external archive. When a small, openly licensed dataset is mirrored, use `data/<dataset>/raw`, `processed`, and `metadata` with immutable source files, checksums, and reproducible transforms. Do not put derived tables beside raw source files.

## 3. Scope boundaries

| Stream | Relationship to MovingSpace | Repository treatment |
|---|---|---|
| Moving-space sensitivity, PEDAT, ALE, moving Galerkin identities | Core | Keep in MovingSpace |
| Structural sensitivity-fidelity benchmarks that exercise the package | Direct benchmark | Keep under `benchmarks/` with a reproducibility manifest |
| Dual-cage FFD / geometry-mechanics research | Adjacent structural research; integrate only where it consumes a stable MovingSpace API | Keep separate until an explicit interface exists |
| CBSM / concrete NDT / local strength calibration | Separate material-measurement research | Do not merge its formal core or datasets into the MovingSpace package; retain staging branches temporarily, then migrate to a dedicated CBSM repository |
| Paper 4: ML-assisted assessment and retrofit decision reliability | Separate downstream engineering manuscript; may consume CBSM and structural solvers | Keep manuscript and experiments in its own research workspace/repository; do not add to MovingSpace core |
| CRT, GACF-DC, GHRS, CSSG and topology-repair experiments | Distinct research workstreams unless a specific reusable MovingSpace dependency is demonstrated | Keep isolated; do not merge into core merely because they use structural examples |

## 4. Current GitHub review queue (snapshot 2026-12-04)

| PR | Branch / subject | Recommended disposition |
|---|---|---|
| #1 | `foundation/verification-first` — initial package, docs and algebraic oracles | CLOSED as duplicate after confirming #2 contains its full branch history and all changes; no merge occurred |
| #2 | `research/pedat-v04a-closure-theorem` — initial package scaffold plus PEDAT-V04A documentation | Active foundation PR; it is ahead of #1 by two commits from the same merge base and contains all #1 changes. Review #2 as the single foundation sequence |
| #3–#4 | CSSG formal/verification work | Keep isolated; merge only after formal build and claim audit |
| #5–#8 | GACF-DC, GHRS and ASTT work | Separate theorem/benchmark streams; do not bundle into MovingSpace package release |
| #9 | CRT column trace-budget probe | Separate benchmark stream pending its own validation |
| #10 | Prior Paper 4 topology-guided repair reproducibility audit | Preserve as a legacy research stream; not current Paper 4 ownership |
| #11–#12 | CBSM Lean core and concrete NDT provenance/data | Preserve as CBSM staging; do not merge into MovingSpace core. Plan migration to a dedicated CBSM repository when repository creation/migration is available |

PR #1 was closed on 2026-12-04 as a verified duplicate of #2 after a branch comparison showed #2 was ahead by two commits, with the same merge base and only two additional changes (README update and PEDAT-V04A document). PR #1 was not merged; no source or history was deleted. PR #2 and the other listed research PRs remain open in the inspected snapshot. This is a review and scope policy, not a claim that proposed branch contents have passed CI.

## 5. Branch and PR policy

Use prefixes:
- `feature/<area>-<short-name>` for package features;
- `fix/<area>-<short-name>` for focused corrections;
- `formal/<area>-<short-name>` for formal proof work;
- `benchmark/<id>-<short-name>` for reproducible benchmark additions;
- `research/<stream>-<short-name>` only for explicitly isolated research staging;
- `chore/<short-name>` for repository governance and maintenance.

Each PR must include: exact scope/non-goals; changed-file inventory; tests and exact commands; CI status and pinned environment; evidence status and limitations; dataset provenance/license/checksum where applicable; and a claim-to-artifact link for research claims.

Do not place multiple independent workstreams in one PR. Avoid parallel PRs that independently add the same package scaffold. If one PR supersedes another, record the dependency and close the duplicate only after verifying that no unique content is lost.

## 6. Data policy

- `raw/` is immutable; never overwrite source files with cleaned or normalized values.
- Preserve source row, specimen/element identifiers, laboratory, position, replicate, units and test method.
- Keep core and cube populations distinct unless a justified model explicitly handles specimen geometry.
- Use grouped splits at specimen/element level; do not leak repeated measurements across train and test.
- Record source DOI/version, license, file inventory, checksum, transformation script and output hash.
- Do not commit private project data or restricted files.

## 7. Release and evidence policy

The package should not receive a research-release tag until package installation/tests pass on pinned supported Python versions; public API and mathematical scope are documented; core benchmark outputs are reproducible from clean inputs; formal claims are labelled correctly and linked to exact Lean build/axiom reports; and no open PR silently changes the package's scope.

A result is not a certificate merely because a model predicts it, a solver converges, or a test passes. Every guarantee is relative to its declared mathematical model, assumptions, verification route and data provenance.

## 8. Migration sequence

1. Review PR #2 as the single foundation sequence; PR #1 is closed as a duplicate.
2. Keep the default branch focused on the MovingSpace package.
3. Move CBSM formal/data work into a dedicated sibling repository when available; preserve original PRs/branches until migration is verified.
4. Keep Paper 4 manuscript, benchmark register and external datasets in the research publication vault or its own repository. MovingSpace may be a pinned dependency, not its manuscript archive.
5. Migrate only verified, reusable components; preserve original branch history and source provenance.
6. Remove or archive old paths only through reviewed PRs after all references and tests are updated.

## 9. Non-actions in this governance PR

This governance PR does not move or delete source files, merge other PRs, change branch protections, change the repository license, or assert that any open branch is validated. PR #1's duplicate closure is documented above; all other state changes require their own evidence and review.