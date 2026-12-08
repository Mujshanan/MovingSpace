# CAL-013 — Multi-provider checkpoint witnessing and rollback detection

CAL-013 extends the CAL-011/012 checkpoint path with portable receipts from multiple
independently configured anchor providers. It provides an explicit witness threshold,
offline bundle verification, and event-history continuity checks between checkpoints.

## Trust model

A CAL checkpoint is still created and signed by the CAL signing key. Each external
provider independently signs a receipt binding its provider ID to the checkpoint hash,
head sequence, and head hash. CAL-013 verifies those receipts against provider-specific
Ed25519 public keys provisioned out of band.

The trust configuration is keyed by provider ID and then by provider signing-key ID:

```python
trusted_provider_keys = {
    "anchor-east": {east_signer.key_id: east_signer.public_key_bytes},
    "anchor-west": {west_signer.key_id: west_signer.public_key_bytes},
    "anchor-backup": {backup_signer.key_id: backup_signer.public_key_bytes},
}
```

Provider IDs must be unique, and one Ed25519 key may not be configured under multiple
provider identities. This prevents a single signing key from being counted several
times under different labels. It does not prove that providers have separate owners,
administrators, networks, storage, or failure domains; those remain deployment and
governance obligations.

## Portable witness bundles

Create a canonical portable bundle from one checkpoint and the receipts returned by
the providers:

```python
from cal import WitnessBundle, verify_witness_bundle

bundle = WitnessBundle.create(checkpoint.to_dict(), provider_receipts)
raw_bundle = bundle.to_bytes()

result = verify_witness_bundle(
    raw_bundle,
    trusted_provider_keys=trusted_provider_keys,
    required_witnesses=2,
    expected_provider_ids=("anchor-east", "anchor-west", "anchor-backup"),
)
assert result.valid
```

The verifier rejects malformed/non-canonical bundles, unknown provider identities,
duplicate provider receipts, reused signing keys across providers, invalid signatures,
receipts for another checkpoint, and a count below the configured threshold. A valid
result reports the exact sorted provider identities that supplied receipts.

The bundle is self-contained for provider-receipt verification and does not contact
the providers. CAL checkpoint signature verification is still a separate required
step: verify the checkpoint against the CAL signing trust roots, or verify the full
CAL-011 evidence export with `EvidenceExport.verify`. A provider quorum does not
replace verification of the event history or CAL signing-key lineage.

## Checkpoint progression and rollback checks

When a previously witnessed checkpoint is available, verify that a newer checkpoint
extends it through the complete event history:

```python
from cal import verify_checkpoint_progression

progress = verify_checkpoint_progression(
    previous_checkpoint.to_dict(),
    current_checkpoint.to_dict(),
    current_export_document["events"],
)
assert progress.extension_verified
```

The progression verifier recomputes each event hash and checks sequence continuity,
previous-hash links, the old witnessed head at its prior sequence, and the new head.
It rejects a lower sequence, a same-sequence different checkpoint, truncated or
tampered event history, and a history that does not extend the previously witnessed
head. An exact same checkpoint is reported as `UNCHANGED`; a valid extension is
reported as `ADVANCED`.

The function expects the complete ordered event history represented by the current
checkpoint. It verifies event-chain continuity, not the CAL checkpoint's Ed25519
signature; verify that signature separately.

## Limits and non-claims

- A threshold of distinct provider IDs and keys is not proof of administrative or
  operational independence.
- This is a client-side witness policy and portable verification format, not a
  distributed consensus protocol, Byzantine fault-tolerant system, or quorum storage
  implementation.
- It does not prevent a provider from withholding service, colluding with other
  providers, or signing conflicting histories. Conflicting receipts supplied together
  are rejected; detection of a provider's undisclosed split view requires independent
  comparison of retained witness bundles.
- No trusted timestamp, WORM storage, HSM/KMS, transparency log, production HA,
  automated key rotation, or automatic trust-root distribution is claimed.
- Provider independence, key custody, backup separation, monitoring, and retention
  policy must be established operationally.
- CAL-013 does not prove solver correctness, physical fidelity, code compliance, or
  engineering safety.

## Validation

The automated tests cover threshold acceptance/rejection, duplicate provider IDs,
provider-key reuse, unknown providers, tampered and mixed-checkpoint receipts,
canonical round-trip, valid progression, rollback, same-sequence forks, and tampered
or non-extending event histories.
