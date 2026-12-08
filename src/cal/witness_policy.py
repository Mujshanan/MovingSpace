"""Hash-bound witness policies and joint old/new quorum transitions (CAL-015)."""
from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .anchoring import Ed25519Signer, _key_id, _verify_signature
from .contracts import canonical_json, content_hash


class WitnessPolicyRejected(ValueError):
    """A witness policy or policy transition violates its trust contract."""


def _is_digest(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _normalise_provider_keys(
    provider_keys: Mapping[str, Mapping[str, bytes]],
) -> dict[str, dict[str, bytes]]:
    if not isinstance(provider_keys, Mapping) or not provider_keys:
        raise WitnessPolicyRejected("provider key policy must not be empty")
    normalized: dict[str, dict[str, bytes]] = {}
    globally_seen: dict[str, str] = {}
    for provider_id, keyring in provider_keys.items():
        if not isinstance(provider_id, str) or not provider_id.strip():
            raise WitnessPolicyRejected("provider identities must be non-empty strings")
        if not isinstance(keyring, Mapping) or not keyring:
            raise WitnessPolicyRejected(f"provider {provider_id!r} has no pinned keys")
        normalized_keys: dict[str, bytes] = {}
        for key_id, public_key in keyring.items():
            if (
                not isinstance(key_id, str)
                or not isinstance(public_key, bytes)
                or len(public_key) != 32
                or _key_id(public_key) != key_id
            ):
                raise WitnessPolicyRejected(
                    f"provider {provider_id!r} has a malformed or mismatched Ed25519 pin"
                )
            prior = globally_seen.get(key_id)
            if prior is not None and prior != provider_id:
                raise WitnessPolicyRejected(
                    "one provider signing key cannot represent multiple provider identities"
                )
            globally_seen[key_id] = provider_id
            normalized_keys[key_id] = public_key
        normalized[provider_id] = dict(sorted(normalized_keys.items()))
    return {provider_id: normalized[provider_id] for provider_id in sorted(normalized)}


def _policy_payload(
    *,
    schema_version: int,
    policy_id: str,
    epoch: int,
    predecessor_policy_hash: str | None,
    provider_keys: Mapping[str, Mapping[str, bytes]],
    required_witnesses: int,
    effective_checkpoint_hash: str,
) -> dict[str, Any]:
    if isinstance(schema_version, bool) or schema_version != 1:
        raise WitnessPolicyRejected("unsupported witness policy schema")
    if not isinstance(policy_id, str) or not policy_id.strip():
        raise WitnessPolicyRejected("policy_id must be a non-empty string")
    if isinstance(epoch, bool) or not isinstance(epoch, int) or epoch < 0:
        raise WitnessPolicyRejected("policy epoch must be a non-negative integer")
    if epoch == 0:
        if predecessor_policy_hash is not None:
            raise WitnessPolicyRejected("genesis policy must not have a predecessor")
    elif not _is_digest(predecessor_policy_hash):
        raise WitnessPolicyRejected("non-genesis policy requires a valid predecessor hash")
    if not _is_digest(effective_checkpoint_hash):
        raise WitnessPolicyRejected("effective checkpoint hash must be a lowercase SHA-256 digest")
    providers = _normalise_provider_keys(provider_keys)
    count = len(providers)
    if (
        isinstance(required_witnesses, bool)
        or not isinstance(required_witnesses, int)
        or required_witnesses <= count // 2
        or required_witnesses > count
    ):
        raise WitnessPolicyRejected(
            "required_witnesses must be a strict majority of the policy provider set"
        )
    encoded = {
        provider_id: {
            key_id: base64.b64encode(public_key).decode("ascii")
            for key_id, public_key in keyring.items()
        }
        for provider_id, keyring in providers.items()
    }
    return {
        "schema_version": schema_version,
        "policy_id": policy_id,
        "epoch": epoch,
        "predecessor_policy_hash": predecessor_policy_hash,
        "provider_keys": encoded,
        "required_witnesses": required_witnesses,
        "effective_checkpoint_hash": effective_checkpoint_hash,
    }


@dataclass(frozen=True, slots=True)
class WitnessPolicy:
    """Immutable canonical provider-membership and threshold policy manifest."""

    schema_version: int
    policy_id: str
    epoch: int
    predecessor_policy_hash: str | None
    provider_keys: Mapping[str, Mapping[str, bytes]]
    required_witnesses: int
    effective_checkpoint_hash: str
    policy_hash: str

    @classmethod
    def create(
        cls,
        *,
        policy_id: str,
        epoch: int,
        predecessor_policy_hash: str | None,
        provider_keys: Mapping[str, Mapping[str, bytes]],
        required_witnesses: int,
        effective_checkpoint_hash: str,
    ) -> WitnessPolicy:
        providers = _normalise_provider_keys(provider_keys)
        payload = _policy_payload(
            schema_version=1,
            policy_id=policy_id,
            epoch=epoch,
            predecessor_policy_hash=predecessor_policy_hash,
            provider_keys=providers,
            required_witnesses=required_witnesses,
            effective_checkpoint_hash=effective_checkpoint_hash,
        )
        digest = content_hash({"witness_policy": payload})
        return cls(
            schema_version=1,
            policy_id=policy_id,
            epoch=epoch,
            predecessor_policy_hash=predecessor_policy_hash,
            provider_keys=providers,
            required_witnesses=required_witnesses,
            effective_checkpoint_hash=effective_checkpoint_hash,
            policy_hash=digest,
        )

    def unsigned_payload(self) -> dict[str, Any]:
        return _policy_payload(
            schema_version=self.schema_version,
            policy_id=self.policy_id,
            epoch=self.epoch,
            predecessor_policy_hash=self.predecessor_policy_hash,
            provider_keys=self.provider_keys,
            required_witnesses=self.required_witnesses,
            effective_checkpoint_hash=self.effective_checkpoint_hash,
        )

    def verify_integrity(self) -> None:
        expected = content_hash({"witness_policy": self.unsigned_payload()})
        if not _is_digest(self.policy_hash) or expected != self.policy_hash:
            raise WitnessPolicyRejected("witness policy hash does not match its canonical manifest")

    def to_dict(self) -> dict[str, Any]:
        self.verify_integrity()
        return {**self.unsigned_payload(), "policy_hash": self.policy_hash}

    def to_bytes(self) -> bytes:
        return canonical_json(self.to_dict()).encode("utf-8")

    @classmethod
    def from_dict(cls, document: Mapping[str, Any]) -> WitnessPolicy:
        if not isinstance(document, Mapping):
            raise WitnessPolicyRejected("witness policy must be an object")
        expected_fields = {
            "schema_version", "policy_id", "epoch", "predecessor_policy_hash",
            "provider_keys", "required_witnesses", "effective_checkpoint_hash", "policy_hash",
        }
        if set(document) != expected_fields:
            raise WitnessPolicyRejected("witness policy has missing or unexpected fields")
        try:
            encoded_keys = document["provider_keys"]
            if not isinstance(encoded_keys, Mapping):
                raise WitnessPolicyRejected("provider_keys must be an object")
            decoded_keys: dict[str, dict[str, bytes]] = {}
            for provider_id, keyring in encoded_keys.items():
                if not isinstance(keyring, Mapping):
                    raise WitnessPolicyRejected("each provider keyring must be an object")
                decoded_keys[provider_id] = {}
                for key_id, encoded in keyring.items():
                    if not isinstance(encoded, str):
                        raise WitnessPolicyRejected("public-key pins must be base64 strings")
                    decoded_keys[provider_id][key_id] = base64.b64decode(encoded, validate=True)
            policy = cls(
                schema_version=document["schema_version"],
                policy_id=document["policy_id"],
                epoch=document["epoch"],
                predecessor_policy_hash=document["predecessor_policy_hash"],
                provider_keys=_normalise_provider_keys(decoded_keys),
                required_witnesses=document["required_witnesses"],
                effective_checkpoint_hash=document["effective_checkpoint_hash"],
                policy_hash=document["policy_hash"],
            )
        except (KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, WitnessPolicyRejected):
                raise
            raise WitnessPolicyRejected(f"malformed witness policy: {exc}") from exc
        policy.verify_integrity()
        return policy

    @classmethod
    def from_bytes(cls, raw: bytes | str) -> WitnessPolicy:
        try:
            decoded = raw.decode("utf-8") if isinstance(raw, bytes) else raw
            document = json.loads(decoded)
        except (UnicodeDecodeError, json.JSONDecodeError, TypeError) as exc:
            raise WitnessPolicyRejected(f"malformed witness policy JSON: {exc}") from exc
        if canonical_json(document) != decoded:
            raise WitnessPolicyRejected("witness policy JSON is not canonical")
        return cls.from_dict(document)


@dataclass(frozen=True, slots=True)
class WitnessPolicyTransition:
    """Jointly signed transition from one policy epoch to its immediate successor."""

    schema_version: int
    old_policy_hash: str
    new_policy_hash: str
    new_epoch: int
    effective_checkpoint_hash: str
    old_signatures: tuple[Mapping[str, str], ...]
    new_signatures: tuple[Mapping[str, str], ...]
    transition_hash: str

    def unsigned_payload(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "old_policy_hash": self.old_policy_hash,
            "new_policy_hash": self.new_policy_hash,
            "new_epoch": self.new_epoch,
            "effective_checkpoint_hash": self.effective_checkpoint_hash,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            **self.unsigned_payload(),
            "old_signatures": [dict(item) for item in self.old_signatures],
            "new_signatures": [dict(item) for item in self.new_signatures],
            "transition_hash": self.transition_hash,
        }

    def to_bytes(self) -> bytes:
        return canonical_json(self.to_dict()).encode("utf-8")

    @classmethod
    def from_dict(cls, document: Mapping[str, Any]) -> WitnessPolicyTransition:
        if not isinstance(document, Mapping):
            raise WitnessPolicyRejected("policy transition must be an object")
        expected_fields = {
            "schema_version", "old_policy_hash", "new_policy_hash", "new_epoch",
            "effective_checkpoint_hash", "old_signatures", "new_signatures",
            "transition_hash",
        }
        if set(document) != expected_fields:
            raise WitnessPolicyRejected("policy transition has missing or unexpected fields")
        old_signatures = document["old_signatures"]
        new_signatures = document["new_signatures"]
        if not isinstance(old_signatures, list) or not isinstance(new_signatures, list):
            raise WitnessPolicyRejected("transition signature sets must be arrays")
        if any(not isinstance(item, dict) for item in old_signatures + new_signatures):
            raise WitnessPolicyRejected("transition signatures must be objects")
        return cls(
            schema_version=document["schema_version"],
            old_policy_hash=document["old_policy_hash"],
            new_policy_hash=document["new_policy_hash"],
            new_epoch=document["new_epoch"],
            effective_checkpoint_hash=document["effective_checkpoint_hash"],
            old_signatures=tuple(dict(item) for item in old_signatures),
            new_signatures=tuple(dict(item) for item in new_signatures),
            transition_hash=document["transition_hash"],
        )

    @classmethod
    def from_bytes(cls, raw: bytes | str) -> WitnessPolicyTransition:
        try:
            decoded = raw.decode("utf-8") if isinstance(raw, bytes) else raw
            document = json.loads(decoded)
        except (UnicodeDecodeError, json.JSONDecodeError, TypeError) as exc:
            raise WitnessPolicyRejected(f"malformed policy transition JSON: {exc}") from exc
        if canonical_json(document) != decoded:
            raise WitnessPolicyRejected("policy transition JSON is not canonical")
        return cls.from_dict(document)

    @classmethod
    def create(
        cls,
        old_policy: WitnessPolicy,
        new_policy: WitnessPolicy,
        *,
        current_checkpoint_hash: str,
        old_signers: Mapping[str, Ed25519Signer],
        new_signers: Mapping[str, Ed25519Signer],
    ) -> WitnessPolicyTransition:
        _validate_transition_link(
            old_policy, new_policy, current_checkpoint_hash=current_checkpoint_hash
        )
        payload = {
            "schema_version": 1,
            "old_policy_hash": old_policy.policy_hash,
            "new_policy_hash": new_policy.policy_hash,
            "new_epoch": new_policy.epoch,
            "effective_checkpoint_hash": current_checkpoint_hash,
        }
        message = canonical_json(payload).encode("utf-8")
        old_signatures = _create_signatures(old_signers, old_policy, message, "old")
        new_signatures = _create_signatures(new_signers, new_policy, message, "new")
        transition_hash = _transition_digest(payload, old_signatures, new_signatures)
        transition = cls(
            schema_version=1,
            old_policy_hash=old_policy.policy_hash,
            new_policy_hash=new_policy.policy_hash,
            new_epoch=new_policy.epoch,
            effective_checkpoint_hash=current_checkpoint_hash,
            old_signatures=old_signatures,
            new_signatures=new_signatures,
            transition_hash=transition_hash,
        )
        verify_witness_policy_transition(
            old_policy,
            new_policy,
            transition,
            current_checkpoint_hash=current_checkpoint_hash,
        )
        return transition


def _validate_transition_link(
    old_policy: WitnessPolicy,
    new_policy: WitnessPolicy,
    *,
    current_checkpoint_hash: str,
) -> None:
    old_policy.verify_integrity()
    new_policy.verify_integrity()
    if old_policy.policy_id != new_policy.policy_id:
        raise WitnessPolicyRejected("policy_id cannot change across a policy transition")
    if new_policy.epoch != old_policy.epoch + 1:
        raise WitnessPolicyRejected("successor policy epoch must increment by exactly one")
    if new_policy.predecessor_policy_hash != old_policy.policy_hash:
        raise WitnessPolicyRejected("successor policy does not name the exact predecessor hash")
    if not _is_digest(current_checkpoint_hash):
        raise WitnessPolicyRejected("current checkpoint hash must be a valid SHA-256 digest")
    if new_policy.effective_checkpoint_hash != current_checkpoint_hash:
        raise WitnessPolicyRejected("successor policy effective checkpoint does not match current head")


def _create_signatures(
    signers: Mapping[str, Ed25519Signer],
    policy: WitnessPolicy,
    message: bytes,
    side: str,
) -> tuple[Mapping[str, str], ...]:
    if not isinstance(signers, Mapping):
        raise WitnessPolicyRejected(f"{side} signers must be a provider-to-signer mapping")
    signatures: list[Mapping[str, str]] = []
    seen: set[str] = set()
    for provider_id, signer in sorted(signers.items()):
        if provider_id in seen:
            raise WitnessPolicyRejected(f"duplicate {side} provider signer")
        seen.add(provider_id)
        if provider_id not in policy.provider_keys:
            raise WitnessPolicyRejected(f"{side} signer {provider_id!r} is not in that policy")
        if not isinstance(signer, Ed25519Signer):
            raise WitnessPolicyRejected(f"{side} signer {provider_id!r} is not an Ed25519Signer")
        if signer.key_id not in policy.provider_keys[provider_id]:
            raise WitnessPolicyRejected(f"{side} signer {provider_id!r} key is not pinned by that policy")
        signatures.append({
            "provider_id": provider_id,
            "key_id": signer.key_id,
            "signature": base64.b64encode(signer.sign(message)).decode("ascii"),
        })
    return tuple(signatures)


def _transition_digest(
    payload: Mapping[str, Any],
    old_signatures: Sequence[Mapping[str, str]],
    new_signatures: Sequence[Mapping[str, str]],
) -> str:
    return content_hash({
        "payload": dict(payload),
        "old_signatures": [dict(item) for item in old_signatures],
        "new_signatures": [dict(item) for item in new_signatures],
    })


def _verify_signature_set(
    signatures: Sequence[Mapping[str, str]],
    policy: WitnessPolicy,
    message: bytes,
    *,
    side: str,
) -> None:
    accepted: set[str] = set()
    for item in signatures:
        if not isinstance(item, Mapping) or set(item) != {"provider_id", "key_id", "signature"}:
            raise WitnessPolicyRejected(f"{side} transition signature has missing or unexpected fields")
        provider_id = item.get("provider_id")
        key_id = item.get("key_id")
        signature = item.get("signature")
        if not isinstance(provider_id, str) or not provider_id.strip() or provider_id in accepted:
            raise WitnessPolicyRejected(f"duplicate or invalid {side} transition signer")
        accepted.add(provider_id)
        if provider_id not in policy.provider_keys:
            raise WitnessPolicyRejected(f"{side} signer {provider_id!r} is outside that policy")
        public_key = policy.provider_keys[provider_id].get(key_id)
        if public_key is None or not isinstance(signature, str):
            raise WitnessPolicyRejected(f"{side} signer key is not pinned by that policy")
        if not _verify_signature(json.loads(message), signature, public_key):
            raise WitnessPolicyRejected(f"invalid {side} transition signature for {provider_id!r}")
    if len(accepted) < policy.required_witnesses:
        raise WitnessPolicyRejected(
            f"{side} transition quorum not met: {len(accepted)} valid signatures, "
            f"{policy.required_witnesses} required"
        )


def verify_witness_policy_transition(
    old_policy: WitnessPolicy,
    new_policy: WitnessPolicy,
    transition: WitnessPolicyTransition,
    *,
    current_checkpoint_hash: str,
) -> None:
    """Verify immediate policy succession and strict-majority signatures on both sides."""
    _validate_transition_link(
        old_policy, new_policy, current_checkpoint_hash=current_checkpoint_hash
    )
    if not isinstance(transition, WitnessPolicyTransition):
        raise WitnessPolicyRejected("transition must be a WitnessPolicyTransition")
    if isinstance(transition.schema_version, bool) or transition.schema_version != 1:
        raise WitnessPolicyRejected("unsupported policy transition schema")
    if (
        isinstance(transition.new_epoch, bool)
        or not isinstance(transition.new_epoch, int)
        or not _is_digest(transition.transition_hash)
    ):
        raise WitnessPolicyRejected("transition epoch or hash is malformed")
    for signature_set in (transition.old_signatures, transition.new_signatures):
        if not isinstance(signature_set, (tuple, list)) or any(
            not isinstance(item, Mapping) for item in signature_set
        ):
            raise WitnessPolicyRejected("transition signature sets are malformed")
        provider_ids = [item.get("provider_id") for item in signature_set]
        if (
            any(not isinstance(provider_id, str) or not provider_id.strip() for provider_id in provider_ids)
            or provider_ids != sorted(provider_ids)
        ):
            raise WitnessPolicyRejected("transition signatures must be sorted by provider identity")
    expected_payload = {
        "schema_version": 1,
        "old_policy_hash": old_policy.policy_hash,
        "new_policy_hash": new_policy.policy_hash,
        "new_epoch": new_policy.epoch,
        "effective_checkpoint_hash": current_checkpoint_hash,
    }
    if transition.unsigned_payload() != expected_payload:
        raise WitnessPolicyRejected("transition payload does not match the supplied policies")
    expected_digest = _transition_digest(
        expected_payload, transition.old_signatures, transition.new_signatures
    )
    if transition.transition_hash != expected_digest:
        raise WitnessPolicyRejected("policy transition hash does not match its signatures")
    message = canonical_json(expected_payload).encode("utf-8")
    # Signatures are over the canonical transition payload itself, not a wrapper.
    _verify_signature_set(transition.old_signatures, old_policy, message, side="old")
    _verify_signature_set(transition.new_signatures, new_policy, message, side="new")
