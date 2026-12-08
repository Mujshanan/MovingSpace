# CAL-011 — Signed Evidence Checkpoints and Portable Verification

CAL-011 adds cryptographically signed checkpoints over the CAL evidence-ledger head,
portable JSON evidence exports, explicit signing-key rotation records, and an adapter
contract for independent external anchoring.

## Signed ledger checkpoints

A checkpoint binds schema version, event count, head sequence, head hash, issuance
time, signature algorithm and a signing-key fingerprint. It is signed with Ed25519.
Verification requires an out-of-band trust mapping from key fingerprint to public-key
bytes. The public key is not self-trusted merely because it appears in an export.

Private keys are caller-owned. CAL does not persist private key material in SQLite,
the export, or the event ledger. Applications must protect private keys using their
own secret-management or hardware-backed key service.

## Key rotation

A rotation event carries the next public key and is signed by the currently trusted
old key. Its effective sequence must equal the rotation event's ledger sequence.
Offline export verification starts from an externally pinned root key, validates each
rotation in order, and requires the final checkpoint to be signed by the resulting
current key. The current implementation supports one root key lineage per export.

## Portable evidence export

EvidenceExport emits canonical JSON containing the full ordered event chain, a signed
checkpoint, and optionally an authenticated external anchor receipt. Verification is
offline and does not need SQLite. It recomputes event hashes and sequence continuity,
validates key rotations, verifies the checkpoint against externally supplied trust
keys, and validates any supplied anchor receipt against separately supplied provider
trust keys.

An export must contain the full event history from sequence 1. A truncated tail cannot
pass checkpoint head comparison. This format is a portable verification package, not
a replacement for the live SQLite ledger or a general-purpose archival container.

## External anchoring contract

AnchorProvider defines the publish operation. A provider must return an Ed25519-signed
AnchorReceipt identifying the checkpoint hash, head sequence and head hash. CAL checks
the receipt against a separately pinned provider public key before accepting it.

This release supplies the protocol and validation path, not a production remote anchor
service. A real provider must be operated independently from the ledger host and retain
receipts/checkpoints under separate administrative control. A file beside the SQLite
database, or a second table in the same database, is not an independent trust anchor.

## Limitations and security obligations

- Ed25519 signatures establish integrity/authenticity relative to trusted public keys;
  they do not establish that a signer is authorized unless the relying party manages
  trust roots and revocation policy correctly.
- Issuance and anchoring timestamps are signed claims, not trusted timestamps.
- No certificate authority, revocation service, HSM/KMS adapter, remote transparency
  log, WORM storage or production external anchor backend is included.
- Canonical JSON follows CAL's documented Python encoding, not RFC 8785 JCS. Cross-
  language verifiers must implement this exact encoding or a future standardized format.
- A checkpoint detects a rewritten or truncated history only if the verifier retains
  an independently trusted checkpoint or obtains an authenticated receipt from an
  independent provider.
- This does not prove solver correctness, physical fidelity, code compliance or safety.
