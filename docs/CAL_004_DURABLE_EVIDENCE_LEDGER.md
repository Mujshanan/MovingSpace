# CAL-004 — Durable append-only evidence ledger

**Status:** prototype on `feature/cal-004-durable-evidence-ledger`.

## Design

CAL-004 adds a SQLite-backed event ledger with:
- atomic append transactions (`BEGIN IMMEDIATE`);
- monotonically increasing sequence numbers;
- canonical JSON payload encoding using CAL's supported JSON subset;
- SHA-256 event hashes linked to the previous event;
- a separately retained ledger-head sequence/hash to detect accidental tail loss;
- database triggers rejecting ordinary event-row UPDATE and DELETE statements;
- ordered replay, including aggregate/task filtering;
- full verification of SQLite integrity, sequence continuity, previous-hash links, payload canonicalization, event hashes, and retained head state;
- a helper to persist a CAL `RunRecord` without modifying its source object.

The database is local and self-contained. CAL-004 does not claim a globally distributed order or cross-ledger consensus.

## Integrity and threat model

The hash chain and persisted head detect payload modification, row deletion/gaps, reordering and inconsistent retained state under the tested threat model. SQLite triggers prevent ordinary accidental or application-level UPDATE/DELETE operations.

They are not a security boundary against an administrator or attacker with write access to the database file. Such an actor can disable triggers, rewrite records and recompute the chain and head. Hashes are not signatures.

## Explicit non-goals

- WORM/immutable hardware or object-lock storage;
- production key custody, digital signatures, identity proof or non-repudiation;
- external anchoring, trusted timestamps or independent witness services;
- backup/restore orchestration, replication, distributed consensus or multi-region durability;
- retention policy, encryption-at-rest, access-control administration or regulatory compliance;
- automatic reconstruction of external solver state.

SQLite durability depends on filesystem and host configuration. Operators must provide backups, access control and operational recovery outside this prototype.

## Validation obligations

Tests cover restart persistence, ordered replay, task filtering, atomic failure behavior, update/delete trigger rejection, payload tampering, tail deletion, middle-row gaps and schema-version rejection. Exact-commit tests and lint are run in Deepnote and GitHub Actions.
