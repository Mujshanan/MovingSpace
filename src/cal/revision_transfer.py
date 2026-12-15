"""Fail-closed CRT certificate transfer guard (CAL P0).

A transfer is PASS only when an immediate-child revision, unchanged requirements,
an exact authorization event, a trusted Ed25519 reviewer signature, a positive
integer slack debit, and a durable ledger append all validate.

This module is a prototype policy boundary, not a complete engineering certificate
issuer. The host must provision trusted reviewer public keys out-of-band.
"""
from __future__ import annotations

import base64
import binascii
import re
from dataclasses import dataclass
from enum import Enum
from typing import Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from .contracts import Verdict, content_hash
from .governance import AuthorizationEvent
from .ledger import DuplicateLedgerEvent, EvidenceLedger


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
    """A PASS certificate whose issuer, scope, and remaining slack are explicit."""

    certificate_id: str
    issuer_id: str
    project_id: str
    revision_hash: str
    requirements_hash: str
    contract_hash: str
    evidence_hash: str
    verdict: Verdict
    remaining_slack_units: int
    certificate_hash: str

    def __post_init__(self) -> None:
        for name in ("certificate_id", "issuer_id", "project_id"):
            _require_text(getattr(self, name), name)
        for name in (
            "revision_hash", "requirements_hash", "contract_hash",
            "evidence_hash", "certificate_hash",
        ):
            _require_hash(getattr(self, name), name)
        if not isinstance(self.verdict, Verdict):
            raise TypeError("verdict must be a Verdict")
        if isinstance(self.remaining_slack_units, bool) or not isinstance(
            self.remaining_slack_units, int
        ):
            raise TypeError("remaining_slack_units must be an integer")
        if self.remaining_slack_units < 0:
            raise ValueError("remaining_slack_units must be non-negative")

    @staticmethod
    def _payload(
        certificate_id: str, issuer_id: str, project_id: str, revision_hash: str,
        requirements_hash: str, contract_hash: str, evidence_hash: str,
        verdict: Verdict, remaining_slack_units: int,
    ) -> dict:
        return {
            "certificate_id": certificate_id,
            "issuer_id": issuer_id,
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
        cls, *, certificate_id: str, issuer_id: str, project_id: str,
        revision: RevisionState, contract_hash: str, evidence_hash: str,
        verdict: Verdict, remaining_slack_units: int,
    ) -> ReusableCertificate:
        for name, value in (("certificate_id", certificate_id), ("issuer_id", issuer_id)):
            _require_text(value, name)
        _require_text(project_id, "project_id")
        _require_hash(contract_hash, "contract_hash")
        _require_hash(evidence_hash, "evidence_hash")
        if not isinstance(verdict, Verdict):
            raise TypeError("verdict must be a Verdict")
        if isinstance(remaining_slack_units, bool) or not isinstance(remaining_slack_units, int):
            raise TypeError("remaining_slack_units must be an integer")
        if remaining_slack_units < 0:
            raise ValueError("remaining_slack_units must be non-negative")
        payload = cls._payload(
            certificate_id, issuer_id, project_id, revision.state_hash,
            revision.requirements_hash, contract_hash, evidence_hash,
            verdict, remaining_slack_units,
        )
        return cls(
            certificate_id=certificate_id, issuer_id=issuer_id, project_id=project_id,
            revision_hash=revision.state_hash, requirements_hash=revision.requirements_hash,
            contract_hash=contract_hash, evidence_hash=evidence_hash, verdict=verdict,
            remaining_slack_units=remaining_slack_units,
            certificate_hash=content_hash(payload),
        )

    def integrity_valid(self) -> bool:
        payload = self._payload(
            self.certificate_id, self.issuer_id, self.project_id, self.revision_hash,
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
    """Signed, state-bound decision authorizing or rejecting one transfer."""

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
    signature_b64: str

    def __post_init__(self) -> None:
        for name in ("decision_id", "principal_id", "reason", "signature_b64"):
            _require_text(getattr(self, name), name)
        for name in (
            "source_certificate_hash", "source_revision_hash",
            "target_revision_hash", "policy_hash", "authorization_event_hash",
            "decision_hash",
        ):
            _require_hash(getattr(self, name), name)
        if not isinstance(self.action, CRTAction):
            raise TypeError("action must be a CRTAction")
        if isinstance(self.debit_units, bool) or not isinstance(self.debit_units, int):
            raise TypeError("debit_units must be an integer")
        if self.debit_units < 0:
            raise ValueError("debit_units must be non-negative")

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
        reason: str, signing_key: Ed25519PrivateKey,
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
        decision_hash = content_hash(payload)
        signature = signing_key.sign(decision_hash.encode("ascii"))
        return cls(
            decision_id=decision_id, action=action,
            source_certificate_hash=source_certificate_hash,
            source_revision_hash=source_revision_hash,
            target_revision_hash=target_revision_hash, policy_hash=policy_hash,
            authorization_event_hash=authorization_event_hash, principal_id=principal_id,
            debit_units=debit_units, reason=reason, decision_hash=decision_hash,
            signature_b64=base64.b64encode(signature).decode("ascii"),
        )

    def integrity_valid(self) -> bool:
        payload = self._payload(
            self.decision_id, self.action, self.source_certificate_hash,
            self.source_revision_hash, self.target_revision_hash, self.policy_hash,
            self.authorization_event_hash, self.principal_id, self.debit_units,
            self.reason,
        )
        return content_hash(payload) == self.decision_hash

    def signature_valid(self, trusted_public_keys: Mapping[str, bytes]) -> bool:
        raw_key = trusted_public_keys.get(self.principal_id)
        if not isinstance(raw_key, bytes) or len(raw_key) != 32:
            return False
        try:
            signature = base64.b64decode(self.signature_b64, validate=True)
            Ed25519PublicKey.from_public_bytes(raw_key).verify(
                signature, self.decision_hash.encode("ascii")
            )
        except (ValueError, TypeError, binascii.Error, InvalidSignature):
            return False
        return True


@dataclass(frozen=True, slots=True)
class TransferOutcome:
    verdict: Verdict
    certificate: ReusableCertificate | None
    reason: str
    decision_hash: str | None = None
    slack_debit_units: int = 0
    ledger_event_hash: str | None = None


class CertificateTransferGuard:
    """Validate CRT, reviewer signature, authorization, and durable closure."""

    @staticmethod
    def authorization_input_hash(
        *, certificate: ReusableCertificate, target: RevisionState,
        policy_hash: str, debit_units: int,
    ) -> str:
        return content_hash({
            "source_certificate_hash": certificate.certificate_hash,
            "target_revision_hash": target.state_hash,
            "policy_hash": policy_hash,
            "debit_units": debit_units,
        })

    @staticmethod
    def _authorization_event_valid(
        event: AuthorizationEvent, decision: CRTDecision,
        certificate: ReusableCertificate, target: RevisionState,
        trusted_authority_public_keys: Mapping[str, bytes],
    ) -> bool:
        payload = {
            "sequence": event.sequence,
            "task_id": event.task_id,
            "operation": event.operation,
            "input_hash": event.input_hash,
            "manifest_hash": event.manifest_hash,
            "principal_id": event.principal_id,
            "action": event.action,
            "scope": event.scope,
            "authorized": event.authorized,
            "reason": event.reason,
            "previous_event_hash": event.previous_event_hash,
            "authority_id": event.authority_id,
        }
        raw_authority_key = trusted_authority_public_keys.get(event.authority_id)
        authority_signature_valid = False
        if isinstance(raw_authority_key, bytes) and len(raw_authority_key) == 32:
            try:
                signature = base64.b64decode(event.signature_b64, validate=True)
                Ed25519PublicKey.from_public_bytes(raw_authority_key).verify(
                    signature, event.event_hash.encode("ascii")
                )
                authority_signature_valid = True
            except (ValueError, TypeError, binascii.Error, InvalidSignature):
                authority_signature_valid = False
        return (
            authority_signature_valid
            and event.authority_id != decision.principal_id
            and content_hash(payload) == event.event_hash
            and event.event_hash == decision.authorization_event_hash
            and event.authorized is True
            and event.principal_id == decision.principal_id
            and event.operation == "certificate_transfer"
            and event.action == CRTAction.TRANSFER.value
            and event.scope == "certificate:transfer"
            and event.task_id == target.revision_id
            and event.manifest_hash == decision.policy_hash
            and event.input_hash == CertificateTransferGuard.authorization_input_hash(
                certificate=certificate, target=target,
                policy_hash=decision.policy_hash, debit_units=decision.debit_units,
            )
        )

    @staticmethod
    def evaluate(
        *, source: RevisionState, target: RevisionState,
        certificate: ReusableCertificate, decision: CRTDecision,
        authorization_event: AuthorizationEvent,
        trusted_public_keys: Mapping[str, bytes],
        trusted_authority_public_keys: Mapping[str, bytes],
        ledger: EvidenceLedger,
    ) -> TransferOutcome:
        def abstain(reason: str) -> TransferOutcome:
            return TransferOutcome(Verdict.ABSTAIN, None, reason, decision.decision_hash)

        try:
            certificate_valid = certificate.integrity_valid()
        except Exception:  # noqa: BLE001 - untrusted evidence must fail closed
            certificate_valid = False
        if not certificate_valid:
            return abstain("source certificate integrity check failed")
        try:
            decision_valid = decision.integrity_valid()
        except Exception:  # noqa: BLE001 - untrusted evidence must fail closed
            decision_valid = False
        if not decision_valid:
            return abstain("CRT decision integrity check failed")
        try:
            signature_valid = decision.signature_valid(trusted_public_keys)
        except Exception:  # noqa: BLE001 - untrusted key material must fail closed
            signature_valid = False
        if not signature_valid:
            return abstain("CRT decision lacks a valid signature from a trusted reviewer")
        try:
            authorization_valid = CertificateTransferGuard._authorization_event_valid(
                authorization_event, decision, certificate, target,
                trusted_authority_public_keys,
            )
        except Exception:  # noqa: BLE001 - malformed authorization must fail closed
            authorization_valid = False
        if not authorization_valid:
            return abstain("authorization event is unsigned, invalid, mismatched, out of scope, or not separated from the reviewer")
        if certificate.verdict is not Verdict.PASS:
            return abstain("only a PASS certificate may be considered for transfer")
        if certificate.issuer_id == decision.principal_id:
            return abstain("certificate issuer cannot authorize transfer of their own certificate")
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

        try:
            ledger_integrity = ledger.verify()
            if not ledger_integrity.valid:
                return abstain("evidence ledger integrity failed before transfer")
            prior_transfers = [
                item for item in ledger.replay()
                if item.event_type == "cal.certificate.transfer.accepted"
            ]
            if any(
                item.payload.get("source_certificate_hash") == certificate.certificate_hash
                or item.payload.get("crt_decision_hash") == decision.decision_hash
                for item in prior_transfers
            ):
                return abstain("source certificate or CRT decision has already been consumed")
        except Exception as exc:  # noqa: BLE001 - replay checks must fail closed
            return abstain(f"evidence ledger replay check failed: {type(exc).__name__}")

        remaining = certificate.remaining_slack_units - decision.debit_units
        new_payload = ReusableCertificate._payload(
            f"{certificate.certificate_id}:transfer:{decision.decision_id}",
            certificate.issuer_id,
            certificate.project_id,
            target.state_hash,
            target.requirements_hash,
            certificate.contract_hash,
            certificate.evidence_hash,
            Verdict.PASS,
            remaining,
        )
        transferred = ReusableCertificate(
            certificate_id=new_payload["certificate_id"],
            issuer_id=new_payload["issuer_id"],
            project_id=new_payload["project_id"],
            revision_hash=new_payload["revision_hash"],
            requirements_hash=new_payload["requirements_hash"],
            contract_hash=new_payload["contract_hash"],
            evidence_hash=new_payload["evidence_hash"],
            verdict=Verdict.PASS,
            remaining_slack_units=remaining,
            certificate_hash=content_hash(new_payload),
        )
        try:
            event = ledger.append_once(
                event_type="cal.certificate.transfer.accepted",
                aggregate_id=target.project_id,
                payload={
                    "source_certificate_hash": certificate.certificate_hash,
                    "transferred_certificate_hash": transferred.certificate_hash,
                    "source_revision_hash": source.state_hash,
                    "target_revision_hash": target.state_hash,
                    "crt_decision_hash": decision.decision_hash,
                    "crt_signature_b64": decision.signature_b64,
                    "authorization_event_hash": authorization_event.event_hash,
                    "reviewer_id": decision.principal_id,
                    "policy_hash": decision.policy_hash,
                    "slack_before_units": certificate.remaining_slack_units,
                    "slack_debit_units": decision.debit_units,
                    "slack_after_units": remaining,
                },
                unique_fields={
                    "source_certificate_hash": certificate.certificate_hash,
                    "crt_decision_hash": decision.decision_hash,
                },
            )
            integrity = ledger.verify()
            if not integrity.valid:
                return abstain("evidence ledger integrity failed after transfer append")
            retained = ledger.replay(aggregate_id=target.project_id)
            if not any(
                item.event_hash == event.event_hash
                and item.event_type == "cal.certificate.transfer.accepted"
                and item.payload.get("crt_decision_hash") == decision.decision_hash
                and item.payload.get("transferred_certificate_hash") == transferred.certificate_hash
                for item in retained
            ):
                return abstain("CRT transfer decision could not be confirmed in the evidence ledger")
        except DuplicateLedgerEvent:
            return abstain("source certificate or CRT decision has already been consumed")
        except Exception as exc:  # noqa: BLE001 - ledger failures must never fail open
            return abstain(f"durable CRT transfer record failed: {type(exc).__name__}")

        return TransferOutcome(
            Verdict.PASS,
            transferred,
            "Signed CRT transfer accepted, authorized, ledger-recorded, and slack-debited.",
            decision.decision_hash,
            decision.debit_units,
            event.event_hash,
        )
