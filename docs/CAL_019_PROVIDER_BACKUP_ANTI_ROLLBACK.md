# CAL-019 — Provider backup, anti-rollback and disaster recovery

## Purpose

CAL-018 provides durable provider policy state but leaves independent backup and anti-rollback controls as deployment obligations. CAL-019 adds a portable snapshot, signed manifest, offline verification and fail-closed restore procedure.

## Backup package

```python
manifest = create_provider_backup(
    "provider.sqlite", "provider-backup.sqlite", "provider-backup.manifest.json",
    provider_id="provider-a", signer=backup_signer, backup_sequence=17,
    previous_manifest_digest=previous_manifest_digest,
)
```

The SQLite online backup API captures a consistent database snapshot, including committed WAL state. The manifest binds provider identity, backup sequence, exact database SHA-256, active policy epoch/digest, retained command count, previous manifest digest, creation time and Ed25519 signing-key identity/signature. The signing private key remains caller-managed. Output paths must be new. The database is published before the manifest; an interrupted pair without its manifest is incomplete and unusable.

## Verification and restore

```python
verified = verify_provider_backup(
    "provider-backup.sqlite", "provider-backup.manifest.json",
    trusted_backup_keys={backup_signer.key_id: backup_signer.public_key_bytes},
    expected_provider_id="provider-a",
)
restore_provider_backup(
    "provider-backup.sqlite", "provider-backup.manifest.json",
    "restored-provider.sqlite",
    trusted_backup_keys={backup_signer.key_id: backup_signer.public_key_bytes},
    expected_manifest_digest=externally_pinned_latest_digest,
    minimum_backup_sequence=externally_pinned_sequence,
    expected_provider_id="provider-a",
)
```

Verification checks the manifest signature/digest, exact database SHA-256, SQLite integrity, provider identity, active policy payload/digest and command count. Restore re-verifies before copying, verifies the staged destination, atomically publishes it, and refuses to overwrite an existing destination.

## Anti-rollback trust boundary

The caller must supply both `expected_manifest_digest` and `minimum_backup_sequence` from an independently retained monotonic authority. The external pin should be held by a separately administered witness/anchor service or protected offline recovery record, not only on the provider host or alongside the backup. A stale backup is rejected if its sequence is below the external minimum or its manifest digest differs from the pinned latest digest.

The manifest's signed sequence and predecessor digest alone do not establish monotonicity: a signer able to issue a fresh manifest for an old database can create a new signed rollback package. CAL-019 does not itself operate an independent monotonic counter, immutable storage, trusted timestamp service or hardware root of trust. If the external pin is lost, replaced or rolled back with the provider host, anti-rollback cannot be claimed.

## Recovery test obligations

The test suite covers successful restore and post-restore receipt access, stale-backup rejection against a newer external pin, database-byte tampering, manifest tampering, missing external pin, destination overwrite refusal and non-genesis chain metadata requirements. Operational drills must additionally test host loss, WAL recovery, independent key recovery, backup retention, restore onto a clean host, and reconciliation with remote witness receipts.

## Claims and non-claims

CAL-019 provides signed backup metadata, byte-integrity verification, SQLite consistency/integrity checks, policy/command-state consistency checks and restore refusal without an external latest-backup pin.

It does not provide WORM storage, an independently operated monotonic service, automatic backup scheduling, encryption-at-rest, key escrow, trusted timestamps, cross-host replication, provider honesty, or proof that backups are geographically/failure-domain independent. Production deployment must independently operate and monitor backup storage, key custody, external pins and recovery drills.

No solver correctness, physical fidelity, code compliance or engineering safety claim is made.

## Validation

CAL-019 is not validated until full pytest and Ruff pass in Deepnote against the exact final commit and GitHub Actions passes on Python 3.11 and 3.12.