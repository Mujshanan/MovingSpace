# CAL-015 — Versioned witness policy and joint-quorum reconfiguration

## Status

Protocol decision for implementation. CAL-015 builds on CAL-014 without changing
CAL-012 single-provider behavior or silently reinterpreting CAL-014 historical bundles.

## Decision

Use a **joint old-policy/new-policy quorum transition certificate** as the primary
reconfiguration authorization model. Do not rely solely on a locally supplied
administrative signature to establish continuity between provider configurations.

A separately protected administrative trust root may be added later for emergency
recovery, but it is not a substitute for the joint certificate in the normal
transition path. If the old policy quorum is unavailable, normal reconfiguration
fails closed. This is an intentional safety-over-availability choice.

## Policy manifest

A canonical WitnessPolicy manifest contains:

- schema version;
- stable policy identifier;
- monotonically increasing integer epoch;
- predecessor policy hash (null only for the pinned genesis policy);
- sorted provider identities;
- each provider's accepted Ed25519 key IDs and public-key bytes;
- strict-majority witness threshold;
- effective checkpoint boundary;
- policy hash computed from the canonical unsigned manifest.

The policy hash is content_hash over the canonical manifest excluding its hash
field and any transition signatures. Provider membership and key pins are part of
the hash. The threshold must satisfy floor(n/2) + 1 <= t <= n.

The genesis policy hash is provisioned out of band and pinned by recovery clients.
A genesis policy is not accepted merely because a file labels itself epoch zero or
one.

## Transition record

A transition from policy P_e to P_(e+1) contains:

- exact predecessor policy hash;
- exact successor policy hash and canonical successor manifest;
- epoch e+1 (no skips or reuse);
- effective checkpoint hash, which must equal the latest checkpoint accepted under
  P_e;
- sorted old-policy provider signatures;
- sorted new-policy provider signatures.

All signatures cover the same canonical transition payload. Each signer is counted
at most once per policy side and must be a provider named by that side's policy with
a key pin valid under that policy.

A transition is valid only when it has both:
- at least P_e.threshold distinct valid signers from the old provider set; and
- at least P_(e+1).threshold distinct valid signers from the new provider set.

A provider present in both sets may sign on both sides using the key pin applicable
to each policy. This is the standard joint-configuration rule: the transition
requires a majority of each configuration, not merely a majority of their union.

## Transition invariants

1. The predecessor hash must equal the currently accepted policy hash.
2. The successor epoch must equal the current epoch plus one.
3. A transition cannot rewrite an existing epoch or branch from a different
   predecessor.
4. The effective checkpoint must equal the old policy's latest accepted checkpoint.
5. Both old and new quorum signatures must verify before any provider commits the
   transition.
6. Each provider persists the accepted epoch, policy hash and transition record
   atomically. It rejects an older epoch, same-epoch different hash, replayed
   transition or wrong predecessor.
7. A newly added provider receives the full verifiable policy chain from the pinned
   genesis policy and the joint transition certificate; it does not accept an
   arbitrary successor policy as its first state.
8. A removed provider retains its old policy history but does not count in the new
   policy's witness quorum.
9. Key rotation, provider replacement, membership changes and threshold changes are
   all policy transitions. Old-key overlap is permitted only when explicitly present
   in the successor policy; retirement is effective at the new epoch.
10. Normal recovery accepts only a witness bundle bound to the currently active
    policy hash and epoch. Historical verification must be an explicit separate mode
    that cannot authorize restoration as current state.

## Checkpoint and witness binding

CAL-015 witness receipts must bind both the checkpoint identity and the active policy
identity (policy_hash, policy_epoch). A portable witness bundle carries the exact
policy manifest/hash and the matching provider receipts. A receipt from an earlier
policy epoch cannot be counted toward a later policy quorum, even if its checkpoint
hash is identical.

A policy transition is committed before new-policy checkpoint publication. The
first checkpoint under the successor policy is therefore witnessed only after the
provider stores have advanced their policy state.

## Persistence and recovery

Each provider's durable store retains:
- latest accepted policy epoch and hash;
- canonical policy manifest;
- transition certificate chain or a verifiable reference to the complete chain;
- latest checkpoint and policy-bound receipt.

The provider HTTP API exposes authenticated policy-state retrieval and transition
submission. Transition submission validates and persists policy state in one database
transaction. A provider that cannot prove the predecessor chain refuses to join the
new policy quorum.

After application-host loss, recovery queries the configured provider set, obtains a
matching current-policy quorum, verifies the policy chain from the pinned genesis
hash, and only then verifies the checkpoint witness quorum and evidence export.

Rollback of a provider database remains outside the guarantee if enough providers
and their independent backups are rolled back together. CAL-015 does not claim WORM
or an external trusted monotonic clock.

## Strict-majority intersection

For a fixed provider set of size n, any two quorums each of size greater than n/2
intersect because:

|Q1 ∩ Q2| >= |Q1| + |Q2| - n > 0.

This result is intra-epoch only. Across epochs, membership and threshold can differ;
the joint transition certificate supplies continuity by requiring a quorum from
both the predecessor and successor configurations to sign the same transition.

This is not distributed consensus or Byzantine fault tolerance. It is a
client-verifiable authorization protocol under the stated provider-key and
provider-operation trust assumptions.

## Migration from CAL-014

- CAL-014's fixed provider-set/threshold configuration becomes the pinned genesis
  policy for the CAL-015 deployment.
- The exact CAL-014 provider IDs, key pins and strict-majority threshold are copied
  into the genesis manifest.
- The genesis policy hash is recorded out of band before enabling CAL-015 recovery.
- No provider membership, threshold or key-pin changes are allowed until the first
  joint transition is completed.
- Existing CAL-014 witness bundles remain valid only for explicitly labelled
  historical verification under the legacy fixed policy. They cannot authorize
  current-state restoration after CAL-015 activation.
- CAL-012 single-provider APIs and CAL-014 legacy clients remain available, but
  deployments must not mix legacy and policy-bound receipts in one quorum.

## Adversarial acceptance tests

- Genesis policy hash mismatch and unsigned/invalid policy rejected.
- Same-epoch policy fork, skipped epoch, replayed transition and predecessor mismatch
  rejected.
- Old quorum present but new quorum absent: transition rejected.
- New quorum present but old quorum absent: transition rejected.
- Disjoint old/new provider sets transition only with both complete quorums.
- Threshold downgrade and provider/key replacement require joint authorization.
- Key overlap accepts old policy receipts only during the explicitly defined epoch;
  retirement rejects them in the new epoch.
- Cross-epoch receipts cannot be mixed to meet threshold.
- Provider restart preserves policy epoch/hash.
- Application-host loss recovers current policy from provider quorum.
- Provider-local stale policy state cannot be selected when a newer policy epoch is
  observed; a newer minority epoch causes fail-closed behavior rather than fallback.
- Atomic transition persistence prevents policy state from advancing without the
  corresponding verified certificate.

## Explicit non-claims

No proof of provider administrative independence, WORM storage, Byzantine fault
tolerance, distributed consensus, trusted timestamp, HSM/KMS, automatic trust-root
distribution, production HA, solver correctness, physical fidelity, code compliance
or engineering safety.
