# CAL-005 — Execution-to-evidence integration

## Objective
Bind CALEngine attempts and outcomes to the CAL-004 durable ledger without changing
the legacy no-ledger execution API.

## Event protocol
When a ledger is injected, CAL commits `cal.run.started` before dispatch. It then
records `cal.execution.completed`, `cal.verification.completed`, the serialized
`cal.run_record`, and finally `cal.run.completed`. Each event carries the run ID,
task ID, operation, deterministic input hash, and optional version-manifest hash.

A failed execution is an execution outcome, not a verifier PASS. It produces ABSTAIN
because verification was not attempted. A verifier exception also produces ABSTAIN.
A ledger append failure is surfaced; the engine does not claim evidence completion.
Failure to write the start event prevents adapter dispatch. Failure after start leaves
an open attempt discoverable through `incomplete_runs()`.

## Recovery semantics
An attempt with a committed start marker and no committed terminal marker is reported
as incomplete. This classification does not infer whether the solver failed, succeeded,
or was interrupted. Recovery is observational; it does not rerun work or fabricate an
outcome.

## Compatibility
`CALEngine(executor)` and `run(task, verifier)` remain valid. Durable recording is
opt-in through `CALEngine(executor, ledger)`. A version manifest may be supplied by
keyword to bind the run to CAL-003 version identifiers.

## Limitations
- The ledger is local SQLite with a hash chain and ordinary-write protection, not WORM
  storage; a privileged actor can rewrite the database and recompute hashes.
- Hashes are not signatures. Principal authentication, key lifecycle, trusted time,
  external anchoring, replication, backups, retention and regulatory controls remain
  outside this milestone.
- Solver/adapter side effects and SQLite commits are not one distributed transaction.
  A process termination can leave a committed open attempt; recovery detects it but
  cannot infer or reverse external side effects.
- Authorization and override events are still created by CAL-003's in-memory
  services. CAL-005 binds run records to version manifests; durable ingestion of
  standalone authorization/override events is provided by explicit ledger append
  helpers and must be invoked by the host at the governance boundary.
- The event protocol is a local evidence trail, not proof of physical correctness,
  solver correctness, code compliance, or engineering approval.
