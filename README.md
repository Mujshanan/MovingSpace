# MovingSpace and CAL

MovingSpace is the research software home for moving-space structural sensitivity analysis. This repository also hosts **CAL (Certified Automation Loop)** as a domain-independent execution, verification and evidence-control kernel.

## CAL status

**CAL-001 core, CAL-002 lifecycle, CAL-003 authorization/override, and CAL-004 durable evidence ledger prototypes (0.4.0), developed on dedicated feature branches.** The kernel separates task execution from independent verification. The lifecycle layer records explicit task states, attempt counts, adapter capability declarations and retry decisions.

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


## CAL-011 — signed evidence checkpoints and portable verification

CAL can create Ed25519-signed checkpoints over the complete evidence-ledger head,
export the ordered event history as canonical JSON, and verify that package offline
against externally pinned public keys. Signed key-rotation events establish a verifiable
single-root signing-key lineage. An external AnchorProvider adapter must return a
provider-signed receipt that is checked against a separately pinned provider key.
Private keys are never stored in the ledger or export.

This release provides the external-anchor interface and receipt verification contract;
it does not ship a production remote anchor service or trusted timestamp. See
[CAL-011](docs/CAL_011_SIGNED_EVIDENCE_CHECKPOINTS.md).


## CAL-012 — independent anchoring and evidence recovery

CAL now includes a separately deployable SQLite-backed anchor-service reference
implementation, an HTTPS client with an out-of-band pinned provider key, monotonic
checkpoint retention with full-chain continuity checks, and verified restoration of a
fresh ledger from a CAL-011 portable export. The reference service is one-ledger-stream
per database and must be deployed on a separate host/account behind a TLS reverse proxy.
Its SQLite store is not WORM and the release does not claim trusted timestamps, HSM,
transparency-log or production HA guarantees.

See [CAL-012 deployment and recovery](docs/CAL_012_INDEPENDENT_ANCHOR_RECOVERY.md).


## CAL-013 — multi-provider checkpoint witnessing

CAL-013 adds canonical portable witness bundles that require a configurable threshold
of distinct provider identities and independently pinned Ed25519 keys. It rejects
duplicate provider receipts, reused provider keys, untrusted or invalid receipts, and
receipts that do not bind the same checkpoint. A separate progression verifier checks
that a newer checkpoint extends the previously witnessed head through the complete,
recomputed event history.

Provider-receipt verification is offline; CAL checkpoint signature and full evidence
verification remain separate obligations. Distinct provider IDs and keys do not prove
independent ownership or failure domains, and this is not a consensus or Byzantine
fault-tolerant protocol.

See [CAL-013 witness specification](docs/CAL_013_MULTI_PROVIDER_WITNESSING.md).


## CAL-014 — quorum-backed recovery and persistent witness state

CAL-014 connects CAL-013 witness bundles to the CAL-012 recovery path. A
`MultiAnchorHTTPClient` coordinates existing HTTPS-pinned provider clients, requires
a configured threshold for publication, and reads the highest provider-retained
checkpoint only when a matching quorum agrees at that maximum sequence. A newer
minority head or same-sequence fork prevents fallback to a lower checkpoint.

Recovery verifies the complete CAL evidence export and CAL signing-key trust, checks
the provider receipt quorum against the exact retained latest checkpoint, and can
optionally verify progression from a previously accepted checkpoint. Restoration
rebuilds a fresh SQLite ledger in a temporary file, rechecks every event hash, and
publishes the destination atomically without overwriting an existing file.

The provider databases are the persistent witness-state authorities: their retained
monotonic heads survive application restart and loss of the original ledger host.
They must be independently administered and backed up. SQLite is not WORM; rollback
or loss of the provider quorum or its backups is outside this guarantee. This is
client-side quorum verification, not distributed consensus or Byzantine fault
tolerance. CAL-012 single-provider APIs remain available unchanged.

See [CAL-014 recovery integration](docs/CAL_014_MULTI_PROVIDER_RECOVERY.md).


## CAL-015 — Authenticated witness-policy epochs

CAL-015 adds canonical witness policies and dual-quorum transitions: the currently
trusted provider policy must authorize a transition and the proposed provider policy
must acknowledge the same exact policy digest. Multi-provider recovery now requires
a previously trusted CAL checkpoint by default. First-time enrollment must explicitly
set `bootstrap=True` and is reported as `BOOTSTRAP`, not continuity-verified recovery.
Policy persistence and activation remain deployment obligations. This is not consensus,
BFT, WORM storage, proof of provider independence, or guaranteed availability.


### CAL-016 — durable witness-policy activation

CAL-016 adds a separate SQLite-backed WitnessPolicyStore for the CAL-015 witness-policy epoch protocol.

- Genesis installation requires explicit bootstrap=True; it is an out-of-band trust decision, not automatic recovery.
- A new policy is accepted only after CAL-015 dual-quorum signature verification and an atomic transaction confirming that it extends the currently active policy by exactly one epoch.
- Accepted and active policy are distinct. The old active policy remains in force until the new policy receives threshold-signed acknowledgements bound to one activation ID, epoch and policy digest.
- Pending acknowledgements and activation state survive application restart. A partial provider response leaves the previous policy active and permits the same activation attempt to resume.
- The local policy event history is canonical, hash-chained and append-only under ordinary SQLite operations. Exported histories can be cryptographically verified and restored into a new database using an externally trusted genesis policy and per-epoch provider key pins.
- Key rotation is explicit per policy digest. Recovery requires the trust-pin map for each historical policy epoch; removing a key from that map causes signatures made by it to fail verification.

The store uses SQLite transactions, WAL and synchronous commits for local crash consistency. It is not WORM storage: a privileged actor able to replace the database, disable triggers and rewrite the complete history is outside the local tamper-evidence guarantee. Retain exported histories and trust pins independently.

The activation threshold is a local governance rule backed by provider signatures. CAL does not yet install policy remotely or perform a distributed atomic commit across provider services. Operators/integrations must deliver the exact policy and activation ID to providers and collect their signed acknowledgements. This is not distributed consensus, BFT, proof of provider independence, trusted timestamping, or guaranteed availability.


### CAL-017 — provider policy distribution and reconciliation

CAL-017 adds canonical provider installation commands and signed RECEIVED/ACTIVATED receipts, bound to an activation ID, policy epoch/digest, predecessor digest and provider key identity. Commands and receipts are retained in the CAL-016 hash-chained policy event history. Retries reuse the same command digest; delayed receipts are reconciled after restart. The prior policy remains active until the same provider set meets both the ACTIVATED receipt and CAL-016 acknowledgement thresholds. Provider adapters must implement durable idempotency; timeouts remain unknown/pending and never count as success.

This is not distributed consensus, global atomic commit, BFT, proof of provider independence, guaranteed availability, or proof that an unresponsive provider installed a policy. See `docs/CAL_017_PROVIDER_POLICY_RECONCILIATION.md`.


### CAL-018 — reference provider adapter and durable remote policy state

CAL-018 adds a file-backed SQLite provider state store, a reference WSGI endpoint, and a concrete `urllib` HTTP adapter for CAL-017. The provider durably records the exact command and a signed RECEIVED receipt before activation; installation and the signed ACTIVATED receipt are committed together. A restart can resume the same command without changing its activation ID or digest. Changed payloads, stale predecessor policies, wrong provider identities and invalid transition proofs fail closed. Historical receipts remain verifiable across key rotation when epoch-specific provider pins are retained by policy digest.

The reference HTTP app supports installation and receipt polling, bounded request/response bodies, explicit timeouts and an optional authorization callback. It is not a hardened public service: production use requires authenticated TLS, secure key custody, host/database protection and independent backups. SQLite is not WORM storage; provider signatures do not prove provider honesty or independence. See [CAL-018 reference provider adapter](docs/CAL_018_REFERENCE_PROVIDER_ADAPTER.md).


### CAL-019 — signed provider backup and anti-rollback restore

CAL-019 adds a portable SQLite backup snapshot and Ed25519-signed manifest binding the exact database bytes, provider identity, active policy epoch/digest and retained command count. Verification checks the manifest signature, database SHA-256, SQLite integrity, policy digest and manifest/database consistency. Restore writes to a new destination atomically and refuses to overwrite an existing database.

Anti-rollback is conditional on an independently retained latest-manifest digest and minimum sequence supplied to restore. The signed sequence and predecessor digest are metadata; a signer or administrator who can replace both the backup and the external pin is outside this guarantee. Keep the latest manifest digest/sequence in a separately administered anchor or offline recovery record. Do not store the only copy beside the provider database.

The backup API uses SQLite's online backup mechanism to obtain a consistent snapshot, including committed WAL state. A database without its matching signed manifest is incomplete and must not be restored. See [CAL-019 provider backup and disaster recovery](docs/CAL_019_PROVIDER_BACKUP_ANTI_ROLLBACK.md).
