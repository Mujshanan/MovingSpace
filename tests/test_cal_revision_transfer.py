from dataclasses import replace

import pytest

from cal import Verdict, content_hash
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
        project_id="project-1",
        revision_id="R1",
        parent_state_hash=None,
        requirements_hash=digest("requirements"),
        physical_state_hash=digest("geometry-R1"),
        computational_state_hash=digest("model-R1"),
    )
    target = RevisionState(
        project_id="project-1",
        revision_id="R2",
        parent_state_hash=source.state_hash,
        requirements_hash=source.requirements_hash,
        physical_state_hash=digest("geometry-R2"),
        computational_state_hash=digest("model-R2"),
    )
    return source, target


def source_certificate(source, *, verdict=Verdict.PASS, slack=100):
    return ReusableCertificate.issue(
        certificate_id="CERT-001",
        project_id=source.project_id,
        revision=source,
        contract_hash=digest("contract"),
        evidence_hash=digest("evidence"),
        verdict=verdict,
        remaining_slack_units=slack,
    )


def decision_for(source, target, certificate, **overrides):
    values = {
        "decision_id": "CRT-001",
        "action": CRTAction.TRANSFER,
        "source_certificate_hash": certificate.certificate_hash,
        "source_revision_hash": source.state_hash,
        "target_revision_hash": target.state_hash,
        "policy_hash": digest("crt-policy"),
        "authorization_event_hash": digest("authorization-event"),
        "principal_id": "authorized-reviewer",
        "debit_units": 25,
        "reason": "Bounded one-hop transfer under approved CRT policy.",
    }
    values.update(overrides)
    return CRTDecision.record(**values)


def test_valid_transfer_is_bound_to_exact_child_and_debits_slack():
    source, target = states()
    certificate = source_certificate(source, slack=100)
    decision = decision_for(source, target, certificate)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision
    )

    assert outcome.verdict is Verdict.PASS
    assert outcome.certificate is not None
    assert outcome.certificate.revision_hash == target.state_hash
    assert outcome.certificate.remaining_slack_units == 75
    assert outcome.slack_debit_units == 25
    assert outcome.certificate.certificate_hash != certificate.certificate_hash


@pytest.mark.parametrize(
    "mutations, expected",
    [
        ({"action": CRTAction.REJECT}, "does not authorize transfer"),
        ({"debit_units": 0}, "positive, explicit slack debit"),
        ({"debit_units": 101}, "exceeds available"),
        ({"target_revision_hash": digest("different-target")}, "exact target revision"),
        ({"source_revision_hash": digest("different-source")}, "different source revision"),
    ],
)
def test_invalid_or_unauthorized_crt_decisions_abstain(mutations, expected):
    source, target = states()
    certificate = source_certificate(source, slack=100)
    decision = decision_for(source, target, certificate, **mutations)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert outcome.certificate is None
    assert expected in outcome.reason


def test_non_pass_source_certificate_cannot_be_transferred():
    source, target = states()
    certificate = source_certificate(source, verdict=Verdict.FAIL)
    decision = decision_for(source, target, certificate)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert "only a PASS" in outcome.reason


def test_changed_requirements_force_full_recertification():
    source, _ = states()
    target = RevisionState(
        project_id="project-1",
        revision_id="R2",
        parent_state_hash=source.state_hash,
        requirements_hash=digest("changed-requirements"),
        physical_state_hash=digest("geometry-R2"),
        computational_state_hash=digest("model-R2"),
    )
    certificate = source_certificate(source)
    decision = decision_for(source, target, certificate)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert "re-certification" in outcome.reason


def test_non_immediate_child_revision_cannot_receive_transfer():
    source, target = states()
    unrelated_parent = RevisionState(
        project_id="project-1",
        revision_id="R0",
        parent_state_hash=None,
        requirements_hash=source.requirements_hash,
        physical_state_hash=digest("geometry-R0"),
        computational_state_hash=digest("model-R0"),
    )
    target = replace(target, parent_state_hash=unrelated_parent.state_hash)
    certificate = source_certificate(source)
    decision = decision_for(source, target, certificate)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert "immediate child" in outcome.reason


def test_certificate_hash_tampering_abstains():
    source, target = states()
    certificate = source_certificate(source)
    tampered = replace(certificate, evidence_hash=digest("forged-evidence"))
    decision = decision_for(source, target, certificate)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=tampered, decision=decision
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert "integrity" in outcome.reason


def test_crt_decision_hash_tampering_abstains():
    source, target = states()
    certificate = source_certificate(source)
    decision = decision_for(source, target, certificate)
    tampered = replace(decision, debit_units=1)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=tampered
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert "decision integrity" in outcome.reason


def test_project_identity_mismatch_abstains():
    source, target = states()
    target = replace(target, project_id="other-project")
    certificate = source_certificate(source)
    decision = decision_for(source, target, certificate)

    outcome = CertificateTransferGuard.evaluate(
        source=source, target=target, certificate=certificate, decision=decision
    )

    assert outcome.verdict is Verdict.ABSTAIN
    assert "project identities differ" in outcome.reason


def test_slack_is_integer_and_nonnegative():
    source, target = states()
    with pytest.raises(TypeError):
        source_certificate(source, slack=10.5)
    certificate = source_certificate(source)
    with pytest.raises(TypeError):
        decision_for(source, target, certificate, debit_units=True)
    with pytest.raises(ValueError):
        decision_for(source, target, certificate, debit_units=-1)
