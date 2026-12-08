# CAL-001 — Core architecture and execution contracts

**Status:** prototype specification, implemented on `feature/cal-001-core-execution`.

## Purpose

Establish a small, domain-independent kernel with an explicit boundary between task declaration, registered operation execution, and independent verification.

## Lifecycle

1. Validate and snapshot a `TaskSpec`.
2. Resolve its named operation in an explicit `RegistryExecutor` registry.
3. Execute the registered handler and capture success or failure.
4. If execution failed, record `ABSTAIN`; do not infer engineering infeasibility.
5. If execution succeeded, require a separately supplied verifier.
6. Missing or failing verifier yields `ABSTAIN`; only the verifier's explicit `PASS` or `FAIL` is retained.
7. Record task input and output content hashes.

## Contracts

- `TaskSpec`: task ID, operation key, JSON-compatible input snapshot.
- `ExecutionResult`: `SUCCEEDED` or `FAILED`, output or error details.
- `VerificationResult`: `PASS`, `FAIL`, or `ABSTAIN`, verifier identity, reason and evidence.
- `RunRecord`: task/input identity, execution record, verification record, output hash.

## Deliberate exclusions

This milestone does not implement production authorization, human override, signed identity, append-only durable storage, RFC 8785 canonicalization, policy versioning, ASTT transition admissibility, GHRS-SCALE gates, solver adapters, or a claim of engineering certification. Those require dedicated contracts and tests in later milestones.

## Acceptance criteria

- Package imports on Python 3.11+.
- Only explicitly registered operation keys can execute.
- Successful execution without an independent verifier returns `ABSTAIN`.
- Handler errors return `FAILED` execution plus `ABSTAIN` verification.
- A verifier may explicitly return `PASS` or `FAIL`.
- Non-finite inputs are rejected and task inputs are detached from caller mutation.
- All tests and lint checks pass in the pinned CI environment.
