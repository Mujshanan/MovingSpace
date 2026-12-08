import base64

import pytest

from cal import Ed25519Signer
from cal.contracts import content_hash
from cal.witness_policy import (
    WitnessPolicy,
    WitnessPolicyRejected,
    WitnessPolicyTransition,
    verify_witness_policy_transition,
)


def keyring(signers):
    return {
        provider_id: {signer.key_id: signer.public_key_bytes}
        for provider_id, signer in signers.items()
    }


def make_policy(policy_id, epoch, predecessor, signers, threshold, checkpoint):
    return WitnessPolicy.create(
        policy_id=policy_id,
        epoch=epoch,
        predecessor_policy_hash=predecessor,
        provider_keys=keyring(signers),
        required_witnesses=threshold,
        effective_checkpoint_hash=checkpoint,
    )


def test_policy_manifest_is_canonical_hash_bound_and_round_trips():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    policy = make_policy("project-A", 0, None, signers, 2, "a" * 64)
    restored = WitnessPolicy.from_bytes(policy.to_bytes())
    assert restored == policy
    assert restored.policy_hash == policy.policy_hash

    tampered = policy.to_dict()
    tampered["required_witnesses"] = 1
    with pytest.raises(WitnessPolicyRejected, match="strict majority"):
        WitnessPolicy.from_dict(tampered)


def test_policy_requires_strict_majority_and_distinct_provider_keys():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    with pytest.raises(WitnessPolicyRejected, match="strict majority"):
        make_policy("project-A", 0, None, signers, 1, "a" * 64)

    duplicate_key = {
        "provider-a": signers["p0"],
        "provider-b": signers["p0"],
        "provider-c": signers["p2"],
    }
    with pytest.raises(WitnessPolicyRejected, match="multiple provider identities"):
        make_policy("project-A", 0, None, duplicate_key, 2, "a" * 64)


def test_disjoint_provider_sets_require_old_and_new_majorities():
    old_signers = {f"old-{i}": Ed25519Signer.generate() for i in range(3)}
    new_signers = {f"new-{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, old_signers, 2, "a" * 64)
    new_policy = make_policy(
        "project-A", 1, old_policy.policy_hash, new_signers, 2, "b" * 64
    )

    transition = WitnessPolicyTransition.create(
        old_policy,
        new_policy,
        current_checkpoint_hash="b" * 64,
        old_signers={k: old_signers[k] for k in ("old-0", "old-2")},
        new_signers={k: new_signers[k] for k in ("new-0", "new-1")},
    )
    verify_witness_policy_transition(
        old_policy, new_policy, transition, current_checkpoint_hash="b" * 64
    )
    restored_transition = type(transition).from_bytes(transition.to_bytes())
    verify_witness_policy_transition(
        old_policy, new_policy, restored_transition, current_checkpoint_hash="b" * 64
    )
    assert len(transition.old_signatures) == 2
    assert len(transition.new_signatures) == 2


@pytest.mark.parametrize(
    ("old_count", "new_count", "expected_side"),
    [(1, 3, "old"), (3, 1, "new")],
)
def test_transition_fails_if_either_policy_quorum_is_missing(
    old_count, new_count, expected_side
):
    old_signers = {f"old-{i}": Ed25519Signer.generate() for i in range(3)}
    new_signers = {f"new-{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, old_signers, 2, "a" * 64)
    new_policy = make_policy(
        "project-A", 1, old_policy.policy_hash, new_signers, 2, "b" * 64
    )
    with pytest.raises(WitnessPolicyRejected, match=f"{expected_side} transition quorum"):
        WitnessPolicyTransition.create(
            old_policy,
            new_policy,
            current_checkpoint_hash="b" * 64,
            old_signers=dict(list(old_signers.items())[:old_count]),
            new_signers=dict(list(new_signers.items())[:new_count]),
        )


def test_threshold_downgrade_is_invalid_even_with_valid_signatures():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, signers, 2, "a" * 64)
    with pytest.raises(WitnessPolicyRejected, match="strict majority"):
        make_policy("project-A", 1, old_policy.policy_hash, signers, 1, "b" * 64)


def test_transition_rejects_skipped_epoch_wrong_predecessor_and_wrong_boundary():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, signers, 2, "a" * 64)

    skipped = make_policy("project-A", 2, old_policy.policy_hash, signers, 2, "b" * 64)
    with pytest.raises(WitnessPolicyRejected, match="increment by exactly one"):
        WitnessPolicyTransition.create(
            old_policy, skipped, current_checkpoint_hash="b" * 64,
            old_signers=signers, new_signers=signers,
        )

    wrong_predecessor = make_policy("project-A", 1, "c" * 64, signers, 2, "b" * 64)
    with pytest.raises(WitnessPolicyRejected, match="exact predecessor"):
        WitnessPolicyTransition.create(
            old_policy, wrong_predecessor, current_checkpoint_hash="b" * 64,
            old_signers=signers, new_signers=signers,
        )

    next_policy = make_policy(
        "project-A", 1, old_policy.policy_hash, signers, 2, "b" * 64
    )
    with pytest.raises(WitnessPolicyRejected, match="effective checkpoint"):
        WitnessPolicyTransition.create(
            old_policy, next_policy, current_checkpoint_hash="d" * 64,
            old_signers=signers, new_signers=signers,
        )


def test_transition_rejects_invalid_signature_even_with_recomputed_transition_hash():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, signers, 2, "a" * 64)
    new_policy = make_policy(
        "project-A", 1, old_policy.policy_hash, signers, 2, "b" * 64
    )
    transition = WitnessPolicyTransition.create(
        old_policy, new_policy, current_checkpoint_hash="b" * 64,
        old_signers=signers, new_signers=signers,
    )
    old_signatures = [dict(item) for item in transition.old_signatures]
    old_signatures[0]["signature"] = base64.b64encode(b"x" * 64).decode("ascii")
    payload = transition.unsigned_payload()
    digest = content_hash({
        "payload": payload,
        "old_signatures": old_signatures,
        "new_signatures": [dict(item) for item in transition.new_signatures],
    })
    forged = WitnessPolicyTransition(
        schema_version=1,
        old_policy_hash=transition.old_policy_hash,
        new_policy_hash=transition.new_policy_hash,
        new_epoch=transition.new_epoch,
        effective_checkpoint_hash=transition.effective_checkpoint_hash,
        old_signatures=tuple(old_signatures),
        new_signatures=transition.new_signatures,
        transition_hash=digest,
    )
    with pytest.raises(WitnessPolicyRejected, match="invalid old transition signature"):
        verify_witness_policy_transition(
            old_policy, new_policy, forged, current_checkpoint_hash="b" * 64
        )


def test_key_rotation_requires_old_key_and_new_key_signatures():
    old_signer = Ed25519Signer.generate()
    new_signer = Ed25519Signer.generate()
    other_old = Ed25519Signer.generate()
    other_new = Ed25519Signer.generate()
    old_signers = {"provider-a": old_signer, "provider-b": other_old}
    new_signers = {"provider-a": new_signer, "provider-c": other_new}
    old_policy = make_policy("project-A", 0, None, old_signers, 2, "a" * 64)
    new_policy = make_policy(
        "project-A", 1, old_policy.policy_hash, new_signers, 2, "b" * 64
    )
    transition = WitnessPolicyTransition.create(
        old_policy,
        new_policy,
        current_checkpoint_hash="b" * 64,
        old_signers=old_signers,
        new_signers=new_signers,
    )
    assert transition.old_signatures[0]["key_id"] == old_signer.key_id
    assert transition.new_signatures[0]["key_id"] == new_signer.key_id


def test_same_policy_epoch_cannot_be_reused_for_a_fork():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, signers, 2, "a" * 64)
    successor_a = make_policy(
        "project-A", 1, old_policy.policy_hash, signers, 2, "b" * 64
    )
    successor_b = make_policy(
        "project-A", 1, old_policy.policy_hash, signers, 3, "b" * 64
    )
    assert successor_a.policy_hash != successor_b.policy_hash
    with pytest.raises(WitnessPolicyRejected, match="transition payload"):
        # A transition signed for one successor cannot authorize another successor.
        transition = WitnessPolicyTransition.create(
            old_policy, successor_a, current_checkpoint_hash="b" * 64,
            old_signers=signers, new_signers=signers,
        )
        verify_witness_policy_transition(
            old_policy, successor_b, transition, current_checkpoint_hash="b" * 64
        )



def test_policy_and_transition_reject_noncanonical_or_extended_documents():
    signers = {f"p{i}": Ed25519Signer.generate() for i in range(3)}
    old_policy = make_policy("project-A", 0, None, signers, 2, "a" * 64)
    new_policy = make_policy(
        "project-A", 1, old_policy.policy_hash, signers, 2, "b" * 64
    )
    transition = WitnessPolicyTransition.create(
        old_policy, new_policy, current_checkpoint_hash="b" * 64,
        old_signers=signers, new_signers=signers,
    )

    extended_policy = old_policy.to_dict()
    extended_policy["unrecognized"] = "must not be ignored"
    with pytest.raises(WitnessPolicyRejected, match="unexpected fields"):
        WitnessPolicy.from_dict(extended_policy)

    extended_transition = transition.to_dict()
    extended_transition["unrecognized"] = "must not be ignored"
    with pytest.raises(WitnessPolicyRejected, match="unexpected fields"):
        WitnessPolicyTransition.from_dict(extended_transition)
