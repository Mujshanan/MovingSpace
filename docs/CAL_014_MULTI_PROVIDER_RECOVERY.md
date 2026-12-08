# CAL-014 — Multi-provider recovery integration and persistent witness state

## Purpose

CAL-014 connects CAL-013's portable witness bundles to CAL-012's external anchor and
recovery workflow. The configured providers retain their latest monotonic checkpoint
state on independently operated services. The client requires a threshold of matching
provider receipts before treating a checkpoint as the recovery authority.

The provider-retained heads are the persistent witness state. They survive restart
of the CAL application and loss of the original ledger host, provided the configured
provider quorum and its independently maintained backups remain available and intact.
No separate local SQLite marker is treated as a trust root.

## Client configuration

Build the existing CAL-012 HTTPS clients with an out-of-band provider ID, pinned
Ed25519 public key, bearer token, and HTTPS origin. Then combine them:

```python
from cal import AnchorHTTPClient, MultiAnchorHTTPClient

providers = {
    "anchor-east": AnchorHTTPClient(
        "https://east.example", provider_id="anchor-east",
        pinned_provider_public_key=east_public_key, bearer_token=east_token,
    ),
    "anchor-west": AnchorHTTPClient(
        "https://west.example", provider_id="anchor-west",
        pinned_provider_public_key=west_public_key, bearer_token=west_token,
    ),
    "anchor-backup": AnchorHTTPClient(
        "https://backup.example", provider_id="anchor-backup",
        pinned_provider_public_key=backup_public_key, bearer_token=backup_token,
    ),
}
anchors = MultiAnchorHTTPClient(providers, required_witnesses=2)
```

The mapping key must match the provider's configured identity. One provider signing
key cannot be counted under multiple identities. Trust pins and bearer credentials
must be provisioned out of band. For provider signing-key rotation, provision the
new key as the primary pin and retain the previous key in
`additional_pinned_provider_public_keys` during the overlap period. This allows
clients to verify the provider's currently retained historical receipt and newly
signed receipts during transition. Remove the old pin only after the provider has
advanced its retained latest checkpoint to a receipt signed by the new key and all
recovery clients have adopted the new trust set. The library does not automate,
authenticate, or distribute trust-root changes.

## Publication

```python
bundle = anchors.publish_export(evidence_export_bytes)
portable_witness_bytes = bundle.to_bytes()
```

Publication sends the same export to each configured provider. A provider outage is
tolerated only if the remaining valid receipts meet the threshold. A bundle is returned
only after the receipts verify against the exact checkpoint and configured provider
set. If fewer than the threshold respond, publication raises `AnchorUnavailable`.
Some providers may already have accepted the checkpoint; retrying the same export is
safe because CAL-012 publication is idempotent.

A provider that responds with invalid or contradictory data is not silently treated
as an outage. The caller must investigate and resolve trust or state conflicts before
continuing.

## Reading persistent witness state

`anchors.latest()` queries each provider's retained latest checkpoint. It selects
only the highest sequence observed and requires the threshold to agree on the same
checkpoint. A lower-sequence provider may be lagging after partial publication. A
higher-sequence minority head prevents fallback to a lower-sequence quorum. Conflicting
checkpoints at the same sequence are rejected.

The provider databases enforce monotonic sequence and event-chain extension during
publication. The client cannot independently prove that a provider's database has
not been privilegedly rewritten or restored from an old backup. Independent backup,
monitoring, access control, and administrative separation are deployment obligations.

The strict-majority rule guarantees quorum intersection only while the exact configured
provider membership and threshold remain unchanged. Changing provider membership or
the threshold is a trust-policy reconfiguration: old and new configurations can have
disjoint majorities. CAL-014 does not encode a policy epoch or authenticate a transition
between configurations. Until a later reconfiguration protocol exists, every such
change requires separately authenticated operator approval and an auditable migration
plan; do not treat a new configuration's majority as proof that it intersects the old one.

## Recovery

```python
from cal import restore_multi_provider_evidence_export

result = restore_multi_provider_evidence_export(
    evidence_export_bytes,
    "recovered-evidence.sqlite",
    anchors,
    trusted_signing_keys=cal_checkpoint_trust_roots,
    revoked_signing_key_ids=revoked_cal_key_ids,
)
```

Recovery requires all of the following:

1. The complete CAL evidence export is canonical and passes offline event-chain,
   checkpoint-signature, and CAL signing-key-lineage verification.
2. The provider quorum returns a valid bundle of distinct pinned receipts.
3. The export's checkpoint exactly matches the latest checkpoint retained by that
   quorum; older, divergent, and not-yet-quorum-witnessed exports are rejected.
4. If `previous_checkpoint` is supplied, CAL verifies it as a trusted signed historical
   prefix (including signing-key rotation lineage), then checks that the full current
   event history extends that checkpoint.
5. The destination does not already exist. Reconstruction occurs in a temporary
   database; every restored event hash and the final ledger head are rechecked before
   atomic hard-link publication.

The multi-provider API keeps the witness bundle separate from the legacy
single-provider `anchor_receipt` field. CAL-012's single-provider functions and
export format remain available; multi-provider recovery rejects a legacy embedded
single-provider receipt to avoid treating it as a quorum.

## Failure behavior

- Provider outage: proceed only when enough providers respond with a matching latest
  head to meet the configured threshold.
- Insufficient publication or latest-state quorum: fail closed.
- Newer minority head: fail closed rather than silently selecting an older quorum.
- Same-sequence fork: fail closed.
- Invalid signature, unknown provider, reused signing key, receipt/checkpoint mismatch,
  malformed bundle or untrusted CAL checkpoint: fail closed.
- Stale or tampered export, incomplete event history, or progression failure: fail
  closed.
- Existing restore destination: refuse to overwrite.

## Trust boundaries and non-claims

- Provider IDs and different public keys do not prove distinct owners, administrators,
  networks, storage systems, or failure domains.
- Quorum intersection is guaranteed only within one fixed provider-set/threshold
  configuration. Cross-configuration continuity and policy-epoch authentication are
  not implemented.
- The protocol is client-side quorum verification, not distributed consensus,
  Byzantine fault tolerance, quorum storage, or guaranteed availability.
- Provider SQLite triggers are not WORM. A privileged actor can rewrite the database;
  rollback of provider databases or loss of the provider quorum requires independently
  retained backups and operator recovery procedures.
- No trusted timestamp, HSM/KMS, transparency log, automatic trust-root distribution,
  production HA, or proof of provider backup integrity is claimed.
- A quorum can be unavailable during partial publication or provider outage; no
  automatic downgrade of the configured threshold occurs.
- No claims of solver correctness, physical fidelity, code compliance, or engineering
  safety are made.

## Validation scope

CAL-014 tests cover quorum publication, outage tolerance, threshold failure, a newer
minority head, same-sequence provider forks, provider database reopen, recovery after
the original ledger host is absent, stale/tampered exports, trusted historical-prefix verification, optional progression,
atomic restore, and provider-key identity constraints. Exact-head Deepnote and GitHub
Actions results must be recorded against the final commit before the draft PR is
considered validated.
