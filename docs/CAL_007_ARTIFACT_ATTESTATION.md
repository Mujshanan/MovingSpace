# CAL-007 — Artifact and manifest attestation

## Objective
Bind the declared CAL VersionManifest to the actual bytes of the solver, verifier,
policy and configuration artifacts used for a ledger-backed run.

## Attestation contract
`ArtifactAttestation.create(manifest, artifact_files)` requires exactly four named
roles: `solver`, `verifier`, `policy`, and `configuration`. Each input must be an
existing regular file and may not be a symbolic link. CAL computes SHA-256 and byte
length for each file and computes a deterministic attestation hash over the manifest
hash and sorted role/hash/size tuples.

The attestation retains host-local paths only to re-read the files during verification.
Paths are deliberately excluded from the durable ledger event. The durable record
contains the manifest hash, attestation hash, roles, SHA-256 values and byte lengths.

## Dispatch protocol
For ledger-backed runs, CALEngine:
1. requires the exact VersionManifest, affirmative CAL-003 AuthorizationEvent and
   ArtifactAttestation;
2. verifies the attestation hash, manifest binding, required role set, file sizes and
   current file content before recording admission;
3. persists the artifact-attestation event and authorization event before run start;
4. includes the attestation hash and role-to-digest map in the run binding and RunRecord;
5. re-reads and re-hashes all four artifacts immediately before adapter dispatch;
6. if that second check fails, records `cal.run.aborted`, does not dispatch, and raises.

`EvidenceLedger.verify_run_closure(run_id)` requires one matching artifact-attestation
event before run start, checks its manifest and role/hash set against the run binding,
and checks that the RunRecord preserves the same attestation identity.

## Compatibility and limits
- Existing CALEngine calls without a ledger remain compatible and do not require an
  ArtifactAttestation.
- The four artifacts are caller-supplied files. CAL does not discover a process's
  actual loaded modules, inspect a container image, resolve dynamic libraries, or prove
  that the adapter executed those exact bytes.
- The pre-dispatch recheck narrows the time-of-check/time-of-use window but does not
  eliminate it. There is no immutable staging, open-file execution, filesystem lock,
  sandbox, or operating-system measured boot.
- The manifest contains declared version labels; CAL now binds those labels to
  caller-supplied artifact bytes, but it does not independently prove those labels
  accurately describe the artifacts.
- SHA-256 hashes are not signatures. No production key lifecycle, trusted timestamp,
  external anchor, WORM storage, or protection against privileged database rewrite.
- Closure proves internal consistency of recorded artifact identity, not solver
  correctness, physical fidelity, code compliance, or engineering safety.
