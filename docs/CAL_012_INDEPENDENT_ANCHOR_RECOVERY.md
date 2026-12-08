# CAL-012 — Independent External Anchoring and Evidence Recovery

CAL-012 adds a separately deployable anchor-service reference implementation, a pinned
HTTPS client, monotonic checkpoint retention, chain-continuity checks, and verified
reconstruction of a fresh CAL SQLite ledger from a portable CAL-011 export.

## Architecture and trust separation

The CAL ledger host creates signed checkpoints and canonical evidence exports. It
publishes the complete export to a separately operated anchor service. The service
runs with its own process, database, provider signing key, administrative credentials,
and backup policy. The client accepts receipts only when the provider identity and
Ed25519 public key match an out-of-band configured pin.

A local adapter or a second file beside the CAL ledger is not an independent anchor.
The reference service can be run on a different host/account; physical and
administrative separation are deployment obligations, not something this library can
prove.

## Anchor service

The reference service is available as \`python -m cal.anchor_service\`. It uses a
separate SQLite database and provides:

- \`POST /v1/checkpoints\`: accept a base64-encoded canonical CAL evidence export.
- \`GET /v1/latest\`: retrieve the latest checkpoint and provider-signed receipt.
- \`GET /v1/checkpoints/{checkpoint_hash}\`: retrieve a retained checkpoint/receipt.
- Bearer-token authentication with constant-time token comparison.
- HTTPS-only client transport; TLS terminates at a separately managed reverse proxy.
- A configured signing-key trust set and optional revoked-key denylist.
- Append-only-by-API checkpoint and receipt retention.

The service is deliberately scoped to one ledger stream per database. Use a distinct
database and provider identity for each independent ledger stream.

### Monotonicity and continuity

The service rejects:
- A lower sequence than its current head.
- A different checkpoint at an already anchored sequence.
- A checkpoint whose full exported event history does not contain the previously
  anchored head hash at the previously anchored sequence.
- Untrusted, malformed, revoked-key, or invalidly signed evidence exports.

Publication is retry-safe. Re-submitting an already accepted checkpoint hash returns
its original receipt, including after later checkpoints have been anchored. This does
not change the latest retained head.

## Client and recovery

\`AnchorHTTPClient\` requires an HTTPS origin, provider ID, pinned 32-byte provider
public key, bearer token, and positive timeout. It does not use trust-on-first-use.
The normal platform TLS certificate validation remains enabled, and the provider's
Ed25519 receipt is independently verified against the pinned key.

\`verify_recovery_export\` first performs CAL-011 offline event-chain/checkpoint
verification, then retrieves the latest external checkpoint and verifies its receipt.
It accepts only an export whose checkpoint hash, sequence, and head hash exactly match
the latest independently retained checkpoint. Older, divergent, and newer-but-not-yet-
anchored exports are rejected as rollback/unanchored states.

\`restore_evidence_export\` reconstructs a new SQLite ledger only after that external
check succeeds. It writes to a temporary database, recomputes every event hash, checks
the final head, and publishes the new destination atomically without overwriting an
existing destination. The recovery result includes the externally retained receipt.

## Run the reference service

Create separate protected files for:
- A 32-byte Ed25519 provider private seed (raw bytes or base64).
- A JSON object mapping trusted CAL signer key IDs to base64 public keys.
- A high-entropy bearer token.
- Optionally, a JSON array of revoked CAL signer key IDs.

Restrict file permissions (for example, owner-readable only), keep the provider seed
and bearer token off the CAL ledger host, and back up the anchor database and trust
configuration independently. Start the service on loopback:

\`\`\`bash
python -m cal.anchor_service \\
  --database /srv/cal-anchor/anchor.sqlite \\
  --provider-id project-a-anchor \\
  --signing-seed-file /etc/cal-anchor/provider.seed \\
  --trusted-keys-file /etc/cal-anchor/trusted-keys.json \\
  --bearer-token-file /etc/cal-anchor/client.token \\
  --revoked-keys-file /etc/cal-anchor/revoked-keys.json \\
  --host 127.0.0.1 --port 8765
\`\`\`

Expose it only through a separately managed TLS reverse proxy. Require TLS, restrict
network access, rotate the bearer token, monitor disk capacity, and test restoration
of the anchor database backup. Do not expose the reference HTTP server directly to
the public internet.

The client must be configured with the provider public key obtained through an
independent authenticated channel, not fetched and trusted from the same endpoint.

## Key revocation and trust-root recovery

The reference service supports an operator-managed revoked-key denylist at startup.
A compromised signer is suspended by adding its key fingerprint to that independently
controlled file and restarting/redeploying the service. The updated denylist must also
be distributed to recovery operators out of band. This release does not yet provide
a signed online revocation protocol, dual-control admin endpoint, or automated key
recovery ceremony.

If the provider signing key is compromised, do not silently replace the pinned key.
Preserve the old provider public key and receipts, establish a new provider key through
an independently authenticated administrative process, publish a documented trust
transition, and update client pins only after two-person review. If the CAL signing key
is compromised, suspend its fingerprint in the anchor service, establish a new CAL
signing root, and use the CAL-011 signed rotation lineage only where the old key can
still be trusted. Otherwise, recovery requires an independently approved new trust
root; do not retroactively assert that the compromised key's signatures are valid.

## Validation and security limits

- The SQLite anchor store is append-only through its API/triggers, not WORM. A
  privileged operator able to rewrite the database can still alter it.
- This is a reference service, not a production-hardened multi-tenant service.
- Bearer authentication is not a substitute for mTLS, network policy, rate limiting,
  secret rotation, audit monitoring, or operational incident response.
- TLS termination, host isolation, independent backups, key custody and revocation
  distribution must be configured by the deployment operator.
- The anchor's \`anchored_at\` value is a signed service claim, not a certified trusted
  timestamp.
- No HSM/KMS, transparency log, WORM storage, quorum consensus or high-availability
  replication is included.
- The service accepts one ledger stream per database.
- This does not prove solver correctness, physical fidelity, code compliance or safety.
