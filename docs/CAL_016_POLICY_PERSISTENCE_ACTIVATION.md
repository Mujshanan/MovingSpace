# CAL-016 — Durable witness-policy activation and recovery governance

## Purpose

CAL-015 defined canonical witness-policy epochs and dual-quorum transitions. CAL-016 adds the durable local state machine needed to retain those decisions across restarts and to distinguish a policy that has been accepted from one that is active.

## State model

- **Bootstrap:** an operator explicitly installs one trusted epoch-zero policy using bootstrap=True. Bootstrap is out-of-band trust provisioning.
- **Accepted:** a transition is verified against the last accepted policy. The old policy must be active, the epoch must increment by exactly one, the predecessor digest must match, and both CAL-015 quorums must verify. The transition event and its hash-chain head are committed in one SQLite transaction.
- **Activating:** one durable activation ID binds the accepted epoch and digest. Provider acknowledgements sign the exact activation ID, epoch, policy digest, provider ID and key ID.
- **Active:** only after at least the policy threshold of distinct valid provider acknowledgements are re-verified does one transaction append the finalization event. Until then the previous active policy remains active.

A pending activation is resumed after restart; it is not silently replaced with a new activation ID. Duplicate provider acknowledgements, stale activation IDs, conflicting policy transitions, epoch skips, replayed transitions and insufficient quorums are rejected.

## Persistence and recovery

The local store uses SQLite WAL, synchronous commits, BEGIN IMMEDIATE, a sequence-checked canonical event log, SHA-256 hash chaining and ordinary append-only triggers. Every read replays and checks the full retained local event history before exposing state.

export_history() emits canonical policy events. verify_history() checks the event chain, the externally trusted genesis policy, each dual-quorum transition, and each activation acknowledgement. Its trust input is keyed by policy digest so historical key rotations can be verified without silently substituting current keys for old keys. A revoked or unavailable historical key pin causes recovery verification to fail closed.

restore_history() refuses an existing destination, verifies the complete source history before import, and reconstructs the event chain in one transaction. A pending activation remains pending after restore and can be resumed with the same activation ID.

## Operational sequence

1. Provision and independently retain the trusted genesis policy and provider public-key pins.
2. Explicitly bootstrap an empty store.
3. Construct and verify a CAL-015 dual-quorum transition; atomically accept it.
4. Distribute the exact new policy digest and activation ID to the new provider set using the deployment's provider adapter.
5. Collect signed acknowledgements and persist each one. Provider outages are tolerated only while the threshold remains attainable.
6. Finalize only after the threshold is met. If not, keep the prior active policy and resume or investigate; do not lower the threshold or skip epochs.
7. Export policy history and retain it, together with epoch-specific trust pins, independently of the local database.

## Failure behavior

- Missing or untrusted genesis policy: reject.
- Invalid, stale, replayed, skipped or forked transition: reject.
- Existing activation or concurrent activation race: reject.
- Stale activation ID, unknown provider, duplicate/conflicting acknowledgement, invalid signature or revoked key: reject.
- Fewer than threshold valid acknowledgements: remain in ACTIVATING; prior active policy remains in force.
- Corrupt, truncated, non-canonical or divergent history: reject.
- Existing recovery destination: refuse to overwrite.
- Missing historical epoch pins during recovery: reject rather than guessing or substituting keys.

## Claims and non-claims

CAL-016 establishes local durable policy-event persistence, transactional acceptance/finalization, threshold-signed activation acknowledgements and cryptographic export/recovery, assuming the local database is available and the supplied genesis policy and epoch-specific trust pins are authentic.

It does not provide WORM storage, protection against a privileged actor replacing and recomputing the local database, distributed consensus, BFT, proof of provider independence, trusted timestamps, a global atomic commit across independent provider services, guaranteed availability, or automated remote policy installation. Provider delivery, remote activation, independent backups, and out-of-band trust provisioning remain deployment/operator obligations.

No solver correctness, physical fidelity, code compliance or engineering safety claim is made.

## Validation

The draft is not considered validated until the full pytest suite and Ruff pass in Deepnote against the exact final commit and GitHub Actions passes on that same commit for Python 3.11 and 3.12. Keep the PR draft and unmerged pending explicit approval.