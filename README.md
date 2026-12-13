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
python -m pytest
ruff check .
```

## Project documents

- [Repository map and governance](docs/REPOSITORY_MAP.md)
- [Detailed research development roadmap (2026-12-09)](docs/DETAILED_DEVELOPMENT_ROADMAP_2026-12-09.md)

- [Research scope](docs/RESEARCH_SCOPE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Verification specification](docs/VERIFICATION_SPECIFICATION.md)
- [PEDAT-V04A closure theorem and moving-domain specialization](docs/PEDAT_V04A_CLOSURE_THEOREM.md)

## Verification-first policy

Every mathematical feature must have documented assumptions, an independent reference calculation, and executable tests. The verification plan includes moving-subspace identities, support/lift kinematics, the fixed-space sensitivity proxy, finite-difference step-size sweeps, estimator bounds, directional ray-fidelity checks, and trial-space refinement.

The current algebraic tests are reference checks for the differentiated discrete Galerkin equations. They are not yet verification of the full research theorems or any certified estimator. The PEDAT theorem is a mathematical result under explicit assumptions; it does not mean that its benchmark, software implementation, or estimators have passed verification.

## License and reuse

The repository is publicly visible, but no open-source license has been selected. Public visibility alone does not grant permission to redistribute, modify, or reuse the code. A license will be added after the project’s licensing terms are decided.

## CAL status

**CAL-010 prototype:** CAL is integrated as a domain-independent execution, verification and evidence-control package alongside the MovingSpace research library. The kernel separates task execution from independent verification. The lifecycle layer records explicit task states, attempt counts, adapter capability declarations and retry decisions.

CAL runs explicitly registered operations and requires an independent verifier before a result can receive `PASS` or `FAIL`. Successful execution without verification produces `ABSTAIN`.

### Authority, lifecycle and evidence invariants

- Registered handlers only; no dynamic code evaluation or implicit tool execution.
- Execution success is not verification. Missing, invalid or failing verification yields `ABSTAIN`.
- Execution failures are not re-labelled as engineering infeasibility.
- Retry requires a declared idempotent adapter, an allow-listed retryable error code and remaining attempts.
- Authorization is fail-closed against explicit principal, operation and scope grants; the host must authenticate principals.
- Human overrides change workflow disposition only and cannot rewrite evidence or turn `FAIL`/`ABSTAIN` into `PASS`.
- CAL-004 persists ordered evidence events in SQLite using atomic append, sequence numbers, canonical payloads, hash chaining and a retained ledger head.
- Ordinary event-row UPDATE/DELETE operations are blocked by database triggers; full verification checks chain links, hashes, sequence continuity and SQLite integrity.
- Hashing uses a deterministic supported JSON subset, not RFC 8785 JCS; hashes are not digital signatures.
- The local SQLite file is not WORM storage: a privileged actor can disable triggers, rewrite the database and recompute hashes. External anchoring, trusted timestamps, signatures, backup/replication and production key/identity lifecycle are not provided.
- CAL remains a verification/evidence kernel, not an engineering solver or professional sign-off authority.

## MovingSpace scope

MovingSpace continues to host research in moving-space structural sensitivity, parameter-dependent Galerkin spaces, geometry/support motion, sensitivity identities and verification-oriented structural mechanics. CAL is a separate package within the repository; its core must remain domain-independent.

## CAL quick start

```python
from cal import (
    AdapterCapabilities,
    RetryPolicy,
    TaskLifecycle,
    TaskState,
)

lifecycle = TaskLifecycle("demo-1", "solve")
lifecycle.validate()
lifecycle.enqueue()
lifecycle.start()

adapter = AdapterCapabilities(
    adapter_id="example.solver",
    operation="solve",
    idempotent=True,
    retryable_error_codes=frozenset({"TEMPORARY_UNAVAILABLE"}),
)
retry_scheduled = lifecycle.fail(
    "TEMPORARY_UNAVAILABLE",
    "Temporary adapter failure",
    adapter=adapter,
    retry_policy=RetryPolicy(max_attempts=2),
)
assert retry_scheduled
assert lifecycle.state is TaskState.QUEUED
```

The task lifecycle is an in-memory control model. It does not itself dispatch work, enforce wall-clock deadlines, or terminate running processes.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
ruff check src/cal tests
```

See [CAL-001 architecture](docs/CAL_001_CORE_ARCHITECTURE.md), [CAL-002 lifecycle](docs/CAL_002_TASK_LIFECYCLE.md), [CAL-003 authorization and overrides](docs/CAL_003_AUTHORIZATION_OVERRIDES.md), and [CAL-004 durable evidence ledger](docs/CAL_004_DURABLE_EVIDENCE_LEDGER.md) for contracts, acceptance criteria and explicit non-goals. Tessera is the downstream engineering workspace and user-facing orchestration platform.


## CAL-005 — execution-to-evidence integration

CALEngine can now accept an optional `EvidenceLedger`. When configured, it commits a
run-start marker before adapter dispatch, records execution and verification outcomes,
persists the RunRecord with its run ID and optional version-manifest hash, and writes a
terminal marker. Open attempts are discoverable after restart through
`CALEngine.incomplete_runs()`. Ledger write failures are surfaced; a failed start write
prevents dispatch, while a later failure leaves a detectable incomplete attempt.

This is a local SQLite evidence trail, not a distributed transaction with external
solver side effects or a WORM/signature-backed audit system. See
`docs/CAL_005_EXECUTION_EVIDENCE_INTEGRATION.md` for the protocol and limitations.


## CAL-006 — execution identity and evidence closure

Ledger-backed CALEngine runs now require an affirmative CAL-003 authorization event
bound exactly to the task, operation, input hash and version manifest. The authorization
event is persisted before dispatch and its hash is included in every run event.

Use `EvidenceLedger.verify_run_closure(run_id)` to independently check the authorization,
ordered execution/verifier/RunRecord/terminal sequence, identity consistency, and the
ledger hash chain. Closure failures are reported; they are never repaired or inferred.
See `docs/CAL_006_EXECUTION_IDENTITY_CLOSURE.md` for acceptance rules and limitations.


## CAL-007 — artifact and manifest attestation

Ledger-backed runs now require content-addressed attestations for the actual solver,
verifier, policy and configuration files. CAL recomputes each file's SHA-256 and size
before adapter dispatch, binds the artifact-set attestation to the VersionManifest,
and records the exact artifact hashes in the evidence ledger and RunRecord.
`EvidenceLedger.verify_run_closure(run_id)` checks that the attestation event precedes
the run and matches its manifest and artifact identity. Local paths are not persisted.
See `docs/CAL_007_ARTIFACT_ATTESTATION.md`.


## CAL-008 — measured execution and runtime identity

Ledger-backed runs now capture a process/runtime measurement bound to the CAL-007
artifact-set attestation. The measurement includes the Python executable digest,
implementation/version, platform facts, process ID, executor implementation source,
selected handler source and code-object digest, and verifier implementation source
and code-object digest when supplied. CAL remeasures these immediately before
dispatch and aborts if the measured identity changes. Local paths are excluded from
durable evidence. This is an in-process measurement, not a hardware or OS root of trust.
See `docs/CAL_008_MEASURED_RUNTIME_IDENTITY.md`.


### CAL-009 / CAL-010 supervised execution

CAL-009 adds content-addressed, best-effort read-only staging and supervised child-process
receipts. CAL-010 integrates this as an explicit opt-in CALEngine mode, binding the staged
bundle to the CAL-007 artifact attestation and carrying process evidence through run
closure. See [CAL-009](docs/CAL_009_SUPERVISED_EXECUTION.md) and
[CAL-010](docs/CAL_010_ATTESTATION_BOUND_SUPERVISED_EXECUTION.md).

The supervised mode requires an explicit command vector and staged entrypoint role.
Child stdout must decode to a JSON object; process failure, output truncation, malformed
output or post-run bundle mutation fails closed and results in ABSTAIN. This is process
separation, not a hardened sandbox or immutable-storage guarantee.
