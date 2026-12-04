# MovingSpace

**MovingSpace** is a research software project for moving-space structural sensitivity analysis: parameter-dependent Galerkin spaces, geometry/support motion, sensitivity identities, a posteriori sensitivity-error estimation, and verification-oriented structural mechanics workflows.

> **Repository status (2026-12-04):** the default branch is still a minimal scaffold. The installable Python package and initial finite-dimensional verification oracles are proposed in open PR #1 and the PEDAT-V04A documentation extension is proposed in open PR #2. Neither is described as merged or fully theorem-validated here.

## Core scope

MovingSpace is intended to support:
- moving/reference-domain and parameter-dependent trial-space representations;
- support and affine-lifting kinematics;
- state and directional-sensitivity verification;
- material-space sensitivity theory and carefully separated Eulerian extensions;
- reproducible structural benchmarks and independent verification.

It is **not** a general-purpose FEM replacement, a general-purpose optimizer, or an umbrella home for every structural research manuscript.

## Repository map

See [docs/REPOSITORY_MAP.md](docs/REPOSITORY_MAP.md) for the intended directory layout, research-stream boundaries, branch/PR policy, evidence rules and current review queue.

## Evidence policy

Use explicit statuses: **PROPOSED**, **IMPLEMENTED**, **NUMERICALLY VERIFIED**, **ANALYTICALLY PROVED**, **FORMALLY VERIFIED**, **EMPIRICAL**, **OPEN**, or **TARGET**. Do not upgrade a status because a branch or manuscript exists. A passing unit test is not a theorem; a theorem source is not compiler-verified until the pinned build and dependency audit pass; a numerical solver result is not a physical safety certificate.

## Development workflow

1. Keep `main` reviewable and reproducible.
2. Use one focused branch and one PR per coherent change.
3. Include tests, exact commands, environment, data provenance and limitations.
4. Keep raw datasets immutable and separate from processed data.
5. Never commit credentials, private building records, or data without a clear redistribution basis.
6. Do not merge research PRs solely to reduce the open-PR count; merge only after the stated review and validation gates pass.

## License

No repository license is currently asserted. Do not assume that repository contents may be redistributed until a license decision is made.