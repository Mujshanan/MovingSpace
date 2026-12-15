"""Fail-closed CRT certificate transfer guard (CAL P0).

This module validates one-hop certificate reuse between immutable revision states.
It does not authenticate principals or verify Ed25519 signatures; callers must
authenticate the authorization event and persist the decision in the trusted ledger.
Slack is represented in integer policy-defined units to avoid floating-point drift.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from .contracts import Verdict, content_hash


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _require_text(value: str, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")


def _require_hash(value: str, field: str) -> None:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise ValueError(f"{field} must be a lowercase SHA-256 digest")


@dataclass(frozen=True, slots=True)
class RevisionState:
    """Canonical identity of one project revision and its engineering state."""

    project_id: str
    revision_id: str
    parent_state_hash: str | None
    requirements_hash: str
    physical_state_hash: str
    computational_state_hash: str

    def __post_init__(self) -> None:
        for name in ("project_id", "revision_id"):
            _require_text(getattr(self, name), name)
        for name in ("requirements_hash", "physical_state_hash", "computational_state_hash"):
            _require_hash(getattr(self, name), name)
        if self.parent_state_hash is not None:
            _require_hash(self.parent_state_hash, "parent_state_hash")

    @property
    def state_hash(self) -> str:
        return content_hash({
            "project_id": self.project_id,
            "revision_id": self.revision_id,
            "parent_state_hash": self.parent_state_hash,
            "requirements_hash": self.requirements_hash,
            "physical_state_hash": self.physical_state_hash,
            "computational_state_hash": self.computational_state_hash,
        })


@dataclass(frozen=True, slots=True)
class ReusableCertificate:
    """A PASS certificate whose reuse scope and remaining slack are explicit."""

    certificate_id: str
    project_id: str
    revision_hash: str
    requirements_hash: str
    contract_hash: str
    evidence_hash: str
    verdict: Verdict
    remaining_slack_units: int
    certificate_hash: str

    @staticmethod
    def _payload(
        certificate_id: str, project_id: str, revision_hash: str,
        requirements_hash: str, contract_hash: str, evidence_hash: str,
        verdict: Verdict, remaining_slack_units: int,
    ) -> dict:
        return {
            "certificate_id": certificate_id,
            "project_id": project_id,
            "revision_hash": revision_hash,
            "requirements_hash": requirements_hash,
            "contract_hash": contract_hash,
            "evidence_hash": evidence_hash,
            "verdict": verdict.value,
            "remaining_slack_units": remaining_slack_units,
        }

    @classmethod
    def issue(
        cls, *, certificate_id: str, project_id: str, revision: RevisionState,
        contract_hash: str, evidence_hash: str, verdict: Verdict,
        remaining_slack_units: int,
    ) -> ReusableCertificate:
        _require_text(certificate_id, "certificate_id")
        _require_hash(contract_hash, "contract_hash")
        _require_hash(evidence_hash, "evidence_hash")
        if not isinstance(verdict, Verdict):
            raise TypeError("verdict must be a Verdict")
        if isinstance(remaining_slack_units, bool) or not isinstance(remaining_slack_units, int):
            raise TypeError("remaining_slack_units must be an integer")
        if remaining_slack_units < 0:
            raise ValueError("remaining_slack_units must be non-negative")
        payload = cls._payload(
            certificate_id, project_id, revision.state_hash, revision.requirements_hash,
            contract_hash, evidence_hash, verdict, remaining_slack_units,
        )
        return cls(
            certificate_id=certificate_id, project_id=project_id,
            revision_hash=revision.state_hash, requirements_hash=revision.requirements_hash,
            contract_hash=contract_hash, evidence_hash=evidence_hash, verdict=verdict,
            remaining_slack_units=remaining_slack_units,
            certificate_hash=content_hash(payload),
        )

    def integrity_valid(self) -> bool:
        payload = self._payload(
            self.certificate_id, self.project_id, self.revision_hash,
            self.requirements_hash, self.contract_hash, self.evidence_hash,
            self.verdict, self.remaining_slack_units,
        )
        return content_hash(payload) == self.certificate_hash


class CRTAction(str, Enum):
    TRANSFER = "TRANSFER"
    REJECT = "REJECT"
    RECERTIFY = "RECERTIFY"


@dataclass(frozen=True, slots=True)
class CRTDecision:
    """Recorded, state-bound decision authorizing or rejecting one transfer."""

    decision_id: str
    action: CRTAction
    source_certificate_hash: str
    source_revision_hash: str
    target_revision_hash: str
    policy_hash: str
    authorization_event_hash: str
    principal_id: str
    debit_units: int
    reason: str
    decision_hash: str

    @staticmethod
    def _payload(
        decision_id: str, action: CRTAction, source_certificate_hash: str,
        source_revision_hash: str, target_revision_hash: str, policy_hash: str,
        authorization_event_hash: str, principal_id: str, debit_units: int,
        reason: str,
    ) -> dict:
        return {
            "decision_id": decision_id,
            "action": action.value,
            "source_certificate_hash": source_certificate_hash,
            "source_revision_hash": source_revision_hash,
            "target_revision_hash": target_revision_hash,
            "policy_hash": policy_hash,
            "authorization_event_hash": authorization_event_hash,
            "principal_id": principal_id,
            "debit_units": debit_units,
            "reason": reason,
        }

    @classmethod
    def record(
        cls, *, decision_id: str, action: CRTAction, source_certificate_hash: str,
        source_revision_hash: str, target_revision_hash: str, policy_hash: str,
        authorization_event_hash: str, principal_id: str, debit_units: int,
        reason: str,
    ) -> CRTDecision:
        for name, value in (
            ("decision_id", decision_id), ("principal_id", principal_id), ("reason", reason),
        ):
            _require_text(value, name)
        for name, value in (
            ("source_certificate_hash", source_certificate_hash),
            ("source_revision_hash", source_revision_hash),
            ("target_revision_hash", target_revision_hash),
            ("policy_hash", policy_hash),
            ("authorization_event_hash", authorization_event_hash),
        ):
            _require_hash(value, name)
        if not isinstance(action, CRTAction):
            raise TypeError("action must be a CRTAction")
        if isinstance(debit_units, bool) or not isinstance(debit_units, int):
            raise TypeError("debit_units must be an integer")
        if debit_units < 0:
            raise ValueError("debit_units must be non-negative")
        payload = cls._payload(
            decision_id, action, source_certificate_hash, source_revision_hash,
            target_revision_hash, policy_hash, authorization_event_hash,
            principal_id, debit_units, reason,
        )
        return cls(
            decision_id=decision_id, action=action,
            source_certificate_hash=source_certificate_hash,
            source_revision_hash=source_revision_hash,
            target_revision_hash=target_revision_hash, policy_hash=policy_hash,
            authorization_event_hash=authorization_event_hash, principal_id=principal_id,
            debit_units=debit_units, reason=reason, decision_hash=content_hash(payload),
        )

    def integrity_valid(self) -> bool:
        payload = self._payload(
            self.decision_id, self.action, self.source_certificate_hash,
            self.source_revision_hash, self.target_revision_hash, self.policy_hash,
            self.authorization_event_hash, self.principal_id, self.debit_units,
            self.reason,
        )
        return content_hash(payload) == self.decision_hash


@dataclass(frozen=True, slots=True)
class TransferOutcome:
    verdict: Verdict
    certificate: ReusableCertificate | None
    reason: str
    decision_hash: str | None = None
    slack_debit_units: int = 0


class CertificateTransferGuard:
    """Validate CRT-governed one-hop transfer; every uncertainty abstains."""

    @staticmethod
    def evaluate(
        *, source: RevisionState, target: RevisionState,
        certificate: ReusableCertificate, decision: CRTDecision,
    ) -> TransferOutcome:
        def abstain(reason: str) -> TransferOutcome:
            return TransferOutcome(Verdict.ABSTAIN, None, reason, decision.decision_hash)

        if not certificate.integrity_valid():
            return abstain("source certificate integrity check failed")
        if not decision.integrity_valid():
            return abstain("CRT decision integrity check failed")
        if certificate.verdict is not Verdict.PASS:
            return abstain("only a PASS certificate may be considered for transfer")
        if certificate.project_id != source.project_id or target.project_id != source.project_id:
            return abstain("source, target, and certificate project identities differ")
        if certificate.revision_hash != source.state_hash:
            return abstain("certificate is not bound to the supplied source revision")
        if target.parent_state_hash != source.state_hash:
            return abstain("transfer must target the immediate child revision")
        if source.state_hash == target.state_hash:
            return abstain("source and target revisions are identical; transfer is not applicable")
        if certificate.requirements_hash != source.requirements_hash:
            return abstain("source certificate requirements identity is inconsistent")
        if target.requirements_hash != source.requirements_hash:
            return abstain("requirements changed; full re-certification is required")
        if decision.source_certificate_hash != certificate.certificate_hash:
            return abstain("CRT decision references a different source certificate")
        if decision.source_revision_hash != source.state_hash:
            return abstain("CRT decision references a different source revision")
        if decision.target_revision_hash != target.state_hash:
            return abstain("CRT decision is not bound to the exact target revision")
        if decision.action is not CRTAction.TRANSFER:
            return abstain("CRT decision does not authorize transfer")
        if decision.debit_units <= 0:
            return abstain("a positive, explicit slack debit is required for transfer")
        if decision.debit_units > certificate.remaining_slack_units:
            return abstain("requested slack debit exceeds available certificate slack")

        remaining = certificate.remaining_slack_units - decision.debit_units
        payload = ReusableCertificate._payload(
            f"{certificate.certificate_id}:transfer:{decision.decision_id}",
            certificate.project_id,
            target.state_hash,
            target.requirements_hash,
            certificate.contract_hash,
            certificate.evidence_hash,
            Verdict.PASS,
            remaining,
        )
        transferred = ReusableCertificate(
            certificate_id=payload["certificate_id"],
            project_id=payload["project_id"],
            revision_hash=payload["revision_hash"],
            requirements_hash=payload["requirements_hash"],
            contract_hash=payload["contract_hash"],
            evidence_hash=payload["evidence_hash"],
            verdict=Verdict.PASS,
            remaining_slack_units=remaining,
            certificate_hash=content_hash(payload),
        )
        return TransferOutcome(
            Verdict.PASS,
            transferred,
            "CRT transfer accepted for the exact immediate child revision; slack debited.",
            decision.decision_hash,
            decision.debit_units,
        )
