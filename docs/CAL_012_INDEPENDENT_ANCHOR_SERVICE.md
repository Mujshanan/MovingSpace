# CAL-012 — Independent External Anchor Service and Evidence Recovery

## Purpose

CAL-011 introduced signed checkpoints and a provider protocol. CAL-012 supplies a
separately deployable reference service that verifies and retains complete portable
evidence exports independently of the source SQLite ledger host.

The service is intentionally a separate deployment unit. Deploy it under a different
host, account, administrative boundary and backup policy from the system that runs CAL.
Running it beside the SQLite file does not create an independent trust anchor.

## Service capabilities

- Per-ledger namespaces, restricted to a safe 1–128 character ASCII identifier.
- Bearer-token authentication for publication, latest-checkpoint and recovery routes.
- Verification of the complete EvidenceExport against configured, externally pinned
  CAL signing trust roots, including signed key-rotation lineage.
- Monotonic checkpoint sequence enforcement, exact duplicate idempotency, same-sequence
  conflict rejection, and event-history prefix checks to detect forks and rollback.
- Ed25519-signed v2 receipts binding provider identity, ledger namespace, checkpoint
  hash/head, evidence-export SHA-256 and an issuance-time claim.
- Atomic file replacement, file and directory fsync, retained checkpoint records and
  retained complete evidence packages.
- Recovery API that rechecks the stored package digest and evidence chain before return.
- Thread-safe publication within the single service process.

## HTTP API

All routes except `GET /health` require `Authorization: Bearer <token>`.

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Liveness and provider identity |
| POST | `/v1/ledgers/{ledger_id}/anchors` | Publish checkpoint plus base64 evidence export |
| GET | `/v1/ledgers/{ledger_id}/latest` | Retrieve latest checkpoint and receipt |
| GET | `/v1/ledgers/{ledger_id}/anchors/{checkpoint_hash}/evidence` | Recover retained export |

The POST body is canonical JSON with `checkpoint` and `evidence_export` fields.
The evidence field is base64-encoded bytes. The service limits decoded exports to
32 MiB. The Python client is `HTTPAnchorProvider`; call
`publish_evidence(ledger_id, checkpoint.to_dict(), export_bytes)`.

The service signs v2 receipts. They are verified with
`verify_anchor_receipt_v2` and the provider's public key pinned out of band. The
legacy CAL-011 v1 receipt protocol remains available and unchanged.

## Running the service

Install the package, then configure these environment variables:

- `CAL_ANCHOR_ROOT`: dedicated persistent storage directory.
- `CAL_ANCHOR_PROVIDER_ID`: stable operator/provider identifier.
- `CAL_ANCHOR_BEARER_TOKEN`: high-entropy API token; never commit it.
- `CAL_ANCHOR_PRIVATE_KEY_B64`: base64-encoded 32-byte Ed25519 private seed.
- `CAL_ANCHOR_TRUSTED_KEYS_JSON`: JSON mapping CAL key fingerprints to base64 public keys.
- Optional `CAL_ANCHOR_HOST` and `CAL_ANCHOR_PORT` (defaults: loopback and 8765).

Start with `cal-anchor-service` or `python -m cal.anchor_service`. The service binds
to loopback by default. For remote clients, place it behind a properly configured TLS
reverse proxy and firewall; do not expose the development HTTP listener directly to
the public internet. Restrict write access to the service process and protect its
private key with an appropriate secret manager or hardware-backed key service.

## Monotonicity and recovery semantics

The service accepts a higher sequence only when the new complete event history retains
the previously anchored event hashes as an exact prefix. It rejects a lower sequence,
a same-sequence different checkpoint, a changed export for an exact duplicate, and a
newer history that forks or omits previously anchored events. Exact duplicate requests
return the originally retained receipt.

Each accepted checkpoint stores its signed checkpoint, receipt and complete evidence
export. Recovery is addressed by ledger namespace and checkpoint hash. On recovery,
the service recomputes the export SHA-256 and reruns offline CAL evidence verification.
The service does not modify or reconstruct a missing source ledger; it returns the
anchored portable evidence package.

## Operational security obligations and limits

- Run the service in a separate administrative and failure domain from the CAL host.
- Use HTTPS through a trusted reverse proxy; bearer tokens are secrets and must be
  rotated. The reference service does not implement OAuth, per-user roles or mTLS.
- Back up the anchor directory independently and regularly test restore to a clean host.
- Pin the service public key independently in clients. Protect the service signing key
  separately from the CAL signing keys.
- The filesystem backend is not WORM. A privileged attacker who can rewrite the anchor
  directory and access its signing key can tamper with stored state and forge receipts.
  For stronger assurance, use separately administered immutable/object-lock storage,
  external transparency publication or a hardware-backed key service.
- The lock protects concurrent requests within one process only. Run one service
  process per storage root; multi-process or clustered writers require a transactional
  shared backend with compare-and-swap semantics.
- The service does not provide trusted timestamps, automatic key revocation, quorum
  approval, guaranteed availability, or a production-grade secret lifecycle.
- The service verifies evidence integrity and checkpoint authority relative to pinned
  keys. It does not prove solver correctness, physical fidelity, code compliance or
  engineering safety.

CAL-012 is a deployable reference implementation and recovery workflow, not a claim
that the current development environment is already an independent production anchor.
