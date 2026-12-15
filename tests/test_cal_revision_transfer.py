from dataclasses import replace

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from cal import (
    AuthorizationGrant,
    AuthorizationService,
    EvidenceLedger,
    Verdict,
    VersionManifest,
    content_hash,
)
from cal.revision_transfer import (
    CRTAction,
    CRTDecision,
    CertificateTransferGuard,
    ReusableCertificate,
    RevisionState,
)


def digest(label: str) -> str:
    return content_hash({"label": label})


def states():
    source = RevisionState(
        project_id="project-1", revision_id="R1", parent_state_hash=None,
        requirements_hash=digest("requirements"),
        physical_state_hash=digest("geometry-R1"),
        computational_state_hash=digest("model-R1"),
    )
    target = RevisionState(
        project_id="project-1", revision_id="R2", parent_state_hash=source.state_hash,
        requirements_hash=source.requirements_hash,
        physical_state_hash=digest("geometry-R2"),
        computational_state_hash=digest("model-R2"),
    )
    return source, target


def make_context(source, target, tmp_path, *, issuer="design-engineer", reviewer="independent-reviewer",
                 verdict=Verdict.PASS, slack=100, debit=25, action=CRTAction.TRANSFER,
                 authority_id="cal-authz-01"):
    private_key = Ed25519PrivateKey.generate()
    authority_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    certificate = ReusableCertificate.issue(
        certificate_id="CERT-001", issuer_id=issuer, project_id=source.project_id,
        revision=source, contract_hash=digest("contract"), evidence_hash=digest("evidence"),
        verdict=verdict, remaining_slack_units=slack,
    )
    manifest = VersionManifest("1", "transfer", "model-1", "solver-1", "crt-policy-1", "verifier-1")
    input_hash = CertificateTransferGuard.authorization_input_hash(
        certificate=certificate, target=target, policy_hash=manifest.manifest_hash,
        debit_units=debit,
    )
    grant = AuthorizationGrant(
        principal_id=reviewer,
        operations=frozenset({"certificate_transfer"}),
        scopes=frozenset({"certificate:transfer"}),
    )
    authority_public_key = authority_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    authorization = AuthorizationService(
        {reviewer: grant}, authority_id=authority_id, signing_key=authority_key
    ).authorize(
        task_id=target.revision_id, operation="certificate_transfer", input_hash=input_hash,
        manifest=manifest, principal_id=reviewer, action=CRTAction.TRANSFER.value,
        scope="certificate:transfer",
    )
    decision = CRTDecision.record(
        decision_id="CRT-001", action=action,
        source_certificate_hash=certificate.certificate_hash,
        source_revision_hash=source.state_hash, target_revision_hash=target.state_hash,
        policy_hash=manifest.manifest_hash,
        authorization_event_hash=authorization.event_hash,
        principal_id=reviewer, debit_units=debit,
        reason="Independent one-hop transfer review.",
        signing_key=private_key,
    )
    ledger = EvidenceLedger(tmp_path / "evidence.sqlite")
    return (
        certificate, decision, authorization, {reviewer: public_key}, ledger,
        private_key, {authority_id: authority_public_key},
    )


def evaluate(source, target, context):
    certificate, decision, authorization, keys, ledger, _, authority_keys = context
    return CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision,
        authorization_event=authorization, trusted_public_keys=keys,
        trusted_authority_public_keys=authority_keys, ledger=ledger,
    )


def test_valid_transfer_is_signed_authorized_recorded_and_debits_slack(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path)
    outcome = evaluate(source, target, context)

    assert outcome.verdict is Verdict.PASS
    assert outcome.certificate is not None
    assert outcome.certificate.revision_hash == target.state_hash
    assert outcome.certificate.remaining_slack_units == 75
    assert outcome.slack_debit_units == 25
    assert outcome.ledger_event_hash is not None
    assert context[4].verify().valid
    events = context[4].replay(aggregate_id="project-1")
    assert len(events) == 1
    assert events[0].event_type == "cal.certificate.transfer.accepted"


def test_untrusted_reviewer_key_abstains_without_ledger_pass(tmp_path):
    source, target = states()
    context = list(make_context(source, target, tmp_path))
    context[3] = {"attacker": b"\x00" * 32}
    outcome = evaluate(source, target, tuple(context))
    assert outcome.verdict is Verdict.ABSTAIN
    assert outcome.certificate is None
    assert context[4].replay() == ()



def test_same_certificate_and_decision_cannot_be_replayed(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path)
    first = evaluate(source, target, context)
    second = evaluate(source, target, context)
    assert first.verdict is Verdict.PASS
    assert second.verdict is Verdict.ABSTAIN
    assert "already been consumed" in second.reason
    accepted = [
        event for event in context[4].replay()
        if event.event_type == "cal.certificate.transfer.accepted"
    ]
    assert len(accepted) == 1


def test_authorization_authority_and_reviewer_must_be_distinct(tmp_path):
    source, target = states()
    context = make_context(
        source, target, tmp_path,
        reviewer="cal-authz-01", authority_id="cal-authz-01",
    )
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert "not separated from the reviewer" in outcome.reason
    assert context[4].replay() == ()


def test_certificate_issuer_cannot_approve_own_transfer(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path, issuer="same-person", reviewer="same-person")
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert "cannot authorize" in outcome.reason


@pytest.mark.parametrize(
    "kwargs, expected",
    [
        ({"action": CRTAction.REJECT}, "does not authorize transfer"),
        ({"debit": 0}, "positive, explicit slack debit"),
        ({"debit": 101, "slack": 100}, "exceeds available"),
    ],
)
def test_invalid_transfer_decisions_abstain(kwargs, expected, tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path, **kwargs)
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert outcome.certificate is None
    assert expected in outcome.reason


def test_non_pass_source_certificate_cannot_be_transferred(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path, verdict=Verdict.FAIL)
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert "only a PASS" in outcome.reason


def test_changed_requirements_force_full_recertification(tmp_path):
    source, _ = states()
    target = RevisionState(
        project_id="project-1", revision_id="R2", parent_state_hash=source.state_hash,
        requirements_hash=digest("changed-requirements"),
        physical_state_hash=digest("geometry-R2"), computational_state_hash=digest("model-R2"),
    )
    context = make_context(source, target, tmp_path)
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert "re-certification" in outcome.reason


def test_non_immediate_child_revision_cannot_receive_transfer(tmp_path):
    source, target = states()
    unrelated = RevisionState(
        project_id="project-1", revision_id="R0", parent_state_hash=None,
        requirements_hash=source.requirements_hash,
        physical_state_hash=digest("geometry-R0"), computational_state_hash=digest("model-R0"),
    )
    target = replace(target, parent_state_hash=unrelated.state_hash)
    context = make_context(source, target, tmp_path)
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert "immediate child" in outcome.reason


def test_certificate_hash_tampering_abstains(tmp_path):
    source, target = states()
    context = list(make_context(source, target, tmp_path))
    context[0] = replace(context[0], evidence_hash=digest("forged-evidence"))
    outcome = evaluate(source, target, tuple(context))
    assert outcome.verdict is Verdict.ABSTAIN
    assert "certificate integrity" in outcome.reason


def test_decision_tampering_abstains(tmp_path):
    source, target = states()
    context = list(make_context(source, target, tmp_path))
    context[1] = replace(context[1], debit_units=1)
    outcome = evaluate(source, target, tuple(context))
    assert outcome.verdict is Verdict.ABSTAIN
    assert "decision integrity" in outcome.reason


def test_authorization_event_tampering_abstains(tmp_path):
    source, target = states()
    context = list(make_context(source, target, tmp_path))
    context[2] = replace(context[2], authorized=False)
    outcome = evaluate(source, target, tuple(context))
    assert outcome.verdict is Verdict.ABSTAIN
    assert "authorization event" in outcome.reason



def test_reviewer_cannot_forge_authorization_event_without_authority_signature(tmp_path):
    source, target = states()
    context = list(make_context(source, target, tmp_path))
    certificate, decision, authorization = context[:3]
    reviewer_key = context[5]

    forged_payload = {
        "sequence": authorization.sequence,
        "task_id": authorization.task_id,
        "operation": authorization.operation,
        "input_hash": authorization.input_hash,
        "manifest_hash": authorization.manifest_hash,
        "principal_id": authorization.principal_id,
        "action": authorization.action,
        "scope": "certificate:*",
        "authorized": True,
        "reason": "forged broader grant",
        "previous_event_hash": authorization.previous_event_hash,
        "authority_id": authorization.authority_id,
    }
    forged_hash = content_hash(forged_payload)
    forged_event = replace(
        authorization,
        scope="certificate:*",
        reason="forged broader grant",
        event_hash=forged_hash,
    )
    forged_decision = CRTDecision.record(
        decision_id="CRT-FORGED-AUTH",
        action=CRTAction.TRANSFER,
        source_certificate_hash=certificate.certificate_hash,
        source_revision_hash=source.state_hash,
        target_revision_hash=target.state_hash,
        policy_hash=decision.policy_hash,
        authorization_event_hash=forged_event.event_hash,
        principal_id=decision.principal_id,
        debit_units=decision.debit_units,
        reason="Reviewer signed a forged authorization event.",
        signing_key=reviewer_key,
    )
    context[1] = forged_decision
    context[2] = forged_event
    outcome = evaluate(source, target, tuple(context))
    assert outcome.verdict is Verdict.ABSTAIN
    assert outcome.certificate is None
    assert "authorization event is unsigned" in outcome.reason
    assert context[4].replay() == ()


def test_signature_from_wrong_private_key_abstains(tmp_path):
    source, target = states()
    context = list(make_context(source, target, tmp_path))
    wrong_key = Ed25519PrivateKey.generate()
    context[1] = replace(
        context[1],
        signature_b64=__import__("base64").b64encode(
            wrong_key.sign(context[1].decision_hash.encode("ascii"))
        ).decode("ascii"),
    )
    outcome = evaluate(source, target, tuple(context))
    assert outcome.verdict is Verdict.ABSTAIN
    assert "trusted reviewer" in outcome.reason


def test_ledger_failure_abstains(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path)
    context[4].close()
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert outcome.certificate is None
    assert "evidence ledger integrity failed before transfer" in outcome.reason


def test_project_identity_mismatch_abstains(tmp_path):
    source, target = states()
    target = replace(target, project_id="other-project")
    context = make_context(source, target, tmp_path)
    outcome = evaluate(source, target, context)
    assert outcome.verdict is Verdict.ABSTAIN
    assert "project identities differ" in outcome.reason


def test_slack_is_integer_and_nonnegative(tmp_path):
    source, target = states()
    with pytest.raises(TypeError):
        make_context(source, target, tmp_path, slack=10.5)
    with pytest.raises(TypeError):
        make_context(source, target, tmp_path, debit=True)
    with pytest.raises(ValueError):
        make_context(source, target, tmp_path, debit=-1)


def test_public_certificate_constructor_rejects_boolean_or_negative_slack(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path)
    certificate = context[0]
    with pytest.raises(TypeError, match="remaining_slack_units must be an integer"):
        replace(certificate, remaining_slack_units=True)
    with pytest.raises(ValueError, match="remaining_slack_units must be non-negative"):
        replace(certificate, remaining_slack_units=-1)


def test_public_decision_constructor_rejects_boolean_debit(tmp_path):
    source, target = states()
    context = make_context(source, target, tmp_path)
    decision = context[1]
    with pytest.raises(TypeError, match="debit_units must be an integer"):
        replace(decision, debit_units=True)
