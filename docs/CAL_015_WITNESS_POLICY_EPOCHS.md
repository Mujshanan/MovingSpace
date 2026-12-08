# CAL-015 — Authenticated witness-policy epochs and continuity-required recovery

## Scope

CAL-015 closes two CAL-014 trust-continuity gaps:

1. A recovery operation cannot claim continuity unless it receives a previously trusted CAL checkpoint and verifies that the complete current event history extends it.
2. Provider membership, provider key pins, or quorum-threshold changes require an authenticated policy transition approved by both the old policy quorum and the proposed new policy quorum.

## Strict recovery and bootstrap

`verify_multi_provider_recovery_export` and
`restore_multi_provider_evidence_export` now require `previous_checkpoint`
by default. The prior checkpoint signature must verify against the supplied CAL
trust roots, its signing key must not be revoked, and CAL-013 progression
verification must establish a valid prefix extension.

For first-time enrollment only, callers may explicitly pass `bootstrap=True`.
The result is labelled `BOOTSTRAP` and has
`extension_verified=False`. Bootstrap proves the current export against its
CAL signature and provider quorum, but does not establish continuity from an
earlier trusted checkpoint. It must not be represented as continuity-verified
recovery. Restore uses the same verification gate.

## Witness policy epochs

`WitnessPolicy` is a canonical document containing:

- monotonically increasing `epoch`;
- provider ID to pinned Ed25519 key-ID mapping;
- required witness threshold;
- predecessor policy digest.

Epoch zero is the genesis policy and has no predecessor. Each subsequent policy
must increment the epoch by exactly one and identify the immediately preceding
policy digest. Provider identities and key IDs must be non-empty and unique;
threshold must be within membership.

A `PolicyTransition` binds the exact proposed policy digest and predecessor
digest. The currently trusted policy's threshold must sign the transition, and
the proposed policy's threshold must also sign/accept that same transition.
Verification uses separately supplied old and new provider trust-pin maps.
A transition with insufficient old authorization or new acceptance is rejected.

This dual-quorum transition is a governance protocol, not consensus. If old and
new membership have no overlap, the transition still requires signatures from
the independently trusted old membership and new membership; no automatic
majority substitution occurs. Emergency recovery must be handled as an explicit,
audited out-of-band bootstrap/re-enrollment decision, not by skipping epochs.

## Example

```python
from cal import (
    WitnessPolicy, create_policy_transition, verify_policy_transition,
)

old_policy = WitnessPolicy.create(
    epoch=0,
    providers={"east": east_signer.key_id, "west": west_signer.key_id,
               "backup": backup_signer.key_id},
    threshold=2,
)
new_policy = WitnessPolicy.create(
    epoch=1,
    providers={"west": west_v2.key_id, "north": north.key_id,
               "backup": backup_signer.key_id},
    threshold=2,
    predecessor_digest=old_policy.digest,
)
transition = create_policy_transition(
    old_policy, new_policy,
    old_signers={"east": east_signer, "west": west_signer},
    new_signers={"west": west_v2, "north": north},
)
verify_policy_transition(
    transition,
    previous=old_policy,
    trusted_old_keys=old_provider_pins,
    trusted_new_keys=new_provider_pins,
)
```

The transition object is portable application data. Deployments must retain the
accepted policy and transition chain independently of the service being recovered.
CAL does not yet implement remote provider-side policy persistence, automatic
policy distribution, or a transactional all-provider activation protocol. An
operator must persist the verified transition and ensure all consumers pin the
resulting epoch before using the new membership.

## Failure behavior

- Missing prior checkpoint in strict recovery: reject.
- Invalid/untrusted/revoked prior checkpoint: reject.
- Invalid event-history extension: reject.
- Explicit bootstrap: accepted only when requested and distinctly labelled.
- Epoch skip, rollback, fork, or predecessor mismatch: reject.
- Old-policy authorization quorum missing: reject.
- New-policy acceptance quorum missing: reject.
- Invalid key pins or signatures: reject.

## Claims and non-claims

CAL-015 establishes offline-verifiable policy transition signatures and strict
client-side continuity checks, assuming supplied trust roots and retained
checkpoints are authentic. It does not prove provider administrative or
infrastructure independence, prevent privileged provider database rollback,
provide WORM storage, distributed consensus, Byzantine fault tolerance,
trusted timestamps, availability, or automated provider activation. Policy
persistence and distribution remain deployment obligations. No claim of solver
correctness, physical fidelity, code compliance, or engineering safety is made.

## Validation

The CAL-015 draft must not be called validated until the full pytest suite and
Ruff pass in Deepnote against the exact final commit and GitHub Actions passes
on that same commit. PR remains draft and unmerged pending explicit approval.
