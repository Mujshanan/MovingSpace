"""Independently deployable filesystem-backed CAL evidence anchor service.

Run this service under a separate operator/account from the source CAL ledger.
Use TLS termination at a trusted reverse proxy in production.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Mapping

from .anchoring import (
    Ed25519Signer, EvidenceExport, _b64, _key_id, _verify_signature,
)
from .contracts import canonical_json

_LEDGER_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_HASH = re.compile(r"^[0-9a-f]{64}$")
_MAX_EXPORT_BYTES = 32 * 1024 * 1024


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp-" + os.urandom(8).hex())
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if temporary.exists():
            temporary.unlink()


@dataclass(frozen=True, slots=True)
class AnchorReceiptV2:
    schema_version: int
    provider_id: str
    ledger_id: str
    checkpoint_hash: str
    head_sequence: int
    head_hash: str
    evidence_sha256: str
    anchored_at: str
    key_id: str
    signature: str

    def unsigned_payload(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version, "algorithm": "Ed25519",
            "provider_id": self.provider_id, "ledger_id": self.ledger_id,
            "checkpoint_hash": self.checkpoint_hash, "head_sequence": self.head_sequence,
            "head_hash": self.head_hash, "evidence_sha256": self.evidence_sha256,
            "anchored_at": self.anchored_at, "key_id": self.key_id,
        }

    def to_dict(self) -> dict[str, Any]:
        return {**self.unsigned_payload(), "signature": self.signature}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AnchorReceiptV2:
        return cls(**{key: data[key] for key in (
            "schema_version", "provider_id", "ledger_id", "checkpoint_hash",
            "head_sequence", "head_hash", "evidence_sha256", "anchored_at",
            "key_id", "signature",
        )})

    @classmethod
    def create(cls, *, provider_id: str, ledger_id: str,
               checkpoint: Mapping[str, Any], evidence_sha256: str,
               signer: Ed25519Signer, anchored_at: str | None = None) -> AnchorReceiptV2:
        unsigned = {
            "schema_version": 2, "algorithm": "Ed25519", "provider_id": provider_id,
            "ledger_id": ledger_id, "checkpoint_hash": checkpoint["checkpoint_hash"],
            "head_sequence": checkpoint["head_sequence"], "head_hash": checkpoint["head_hash"],
            "evidence_sha256": evidence_sha256, "anchored_at": anchored_at or _now(),
            "key_id": signer.key_id,
        }
        signature = _b64(signer.sign(canonical_json(unsigned).encode("utf-8")))
        return cls(2, provider_id, ledger_id, unsigned["checkpoint_hash"],
                   unsigned["head_sequence"], unsigned["head_hash"], evidence_sha256,
                   unsigned["anchored_at"], signer.key_id, signature)


def verify_anchor_receipt_v2(receipt: AnchorReceiptV2 | Mapping[str, Any],
                             trusted_provider_keys: Mapping[str, bytes], *,
                             ledger_id: str | None = None,
                             checkpoint: Mapping[str, Any] | None = None,
                             evidence_sha256: str | None = None) -> tuple[bool, tuple[str, ...]]:
    data = receipt.to_dict() if isinstance(receipt, AnchorReceiptV2) else dict(receipt)
    errors: list[str] = []
    try:
        fields = (
            "schema_version", "algorithm", "provider_id", "ledger_id", "checkpoint_hash",
            "head_sequence", "head_hash", "evidence_sha256", "anchored_at", "key_id",
        )
        unsigned = {field: data[field] for field in fields}
        public = trusted_provider_keys.get(str(unsigned["key_id"]))
        if unsigned["schema_version"] != 2 or unsigned["algorithm"] != "Ed25519":
            errors.append("unsupported CAL anchor receipt schema or algorithm")
        elif public is None:
            errors.append("anchor receipt signing key is not trusted")
        elif _key_id(public) != unsigned["key_id"] or not _verify_signature(
            unsigned, str(data["signature"]), public
        ):
            errors.append("anchor receipt signature or key fingerprint is invalid")
        if ledger_id is not None and unsigned["ledger_id"] != ledger_id:
            errors.append("anchor receipt ledger namespace mismatch")
        if checkpoint is not None:
            for field in ("checkpoint_hash", "head_sequence", "head_hash"):
                if unsigned[field] != checkpoint.get(field):
                    errors.append(f"anchor receipt {field} does not match checkpoint")
        if evidence_sha256 is not None and unsigned["evidence_sha256"] != evidence_sha256:
            errors.append("anchor receipt evidence digest mismatch")
        if not _HASH.fullmatch(str(unsigned["evidence_sha256"])):
            errors.append("anchor receipt evidence digest is malformed")
    except (KeyError, TypeError, ValueError) as exc:
        errors.append(f"malformed CAL anchor receipt: {exc}")
    return not errors, tuple(errors)


class FilesystemAnchorStore:
    """Durable monotonic anchor store; deploy on independently administered storage."""

    def __init__(self, root: str | Path, *, provider_id: str, signer: Ed25519Signer,
                 trusted_signing_keys: Mapping[str, bytes]):
        if not provider_id.strip():
            raise ValueError("provider_id must not be empty")
        if not trusted_signing_keys:
            raise ValueError("at least one CAL signing trust root is required")
        self.root = Path(root).resolve()
        self.provider_id = provider_id
        self.signer = signer
        self.trusted_signing_keys = dict(trusted_signing_keys)
        self._lock = threading.RLock()
        self.root.mkdir(parents=True, exist_ok=True)

    def _ledger_dir(self, ledger_id: str) -> Path:
        if not isinstance(ledger_id, str) or not _LEDGER_ID.fullmatch(ledger_id):
            raise ValueError("ledger_id must be 1-128 safe ASCII characters")
        return self.root / hashlib.sha256(ledger_id.encode("utf-8")).hexdigest()

    def _read_json(self, path: Path) -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))

    def _load_latest(self, ledger_id: str, ledger_dir: Path) -> dict[str, Any] | None:
        """Reconstruct the head from retained signed records; never trust only latest.json."""
        anchors_dir = ledger_dir / "anchors"
        if not anchors_dir.exists():
            return None
        records: list[tuple[int, dict[str, Any], list[str]]] = []
        provider_trust = {self.signer.key_id: self.signer.public_key_bytes}
        for record_path in sorted(anchors_dir.glob("*.json")):
            if record_path.name.endswith(".evidence.json"):
                continue
            record = self._read_json(record_path)
            checkpoint = record["checkpoint"]
            receipt = record["receipt"]
            if record.get("ledger_id") != ledger_id:
                raise ValueError("anchor record ledger namespace mismatch")
            checkpoint_hash = checkpoint["checkpoint_hash"]
            if record_path.stem != checkpoint_hash:
                raise ValueError("anchor record filename does not match checkpoint identity")
            evidence_path = anchors_dir / (checkpoint_hash + ".evidence.json")
            raw = evidence_path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if digest != record.get("evidence_sha256"):
                raise ValueError("retained evidence export digest mismatch")
            valid_receipt, receipt_errors = verify_anchor_receipt_v2(
                receipt, provider_trust, ledger_id=ledger_id,
                checkpoint=checkpoint, evidence_sha256=digest,
            )
            if not valid_receipt:
                raise ValueError("retained anchor receipt invalid: " + "; ".join(receipt_errors))
            verification = EvidenceExport.verify(raw, self.trusted_signing_keys)
            if not verification.valid:
                raise ValueError("retained evidence export invalid: " + "; ".join(verification.errors))
            document = json.loads(raw.decode("utf-8"))
            if document.get("checkpoint") != checkpoint:
                raise ValueError("retained checkpoint differs from its evidence export")
            metadata = {
                "ledger_id": ledger_id, "checkpoint_hash": checkpoint_hash,
                "head_sequence": checkpoint["head_sequence"], "head_hash": checkpoint["head_hash"],
                "evidence_sha256": digest, "receipt": receipt,
            }
            hashes = [event["event_hash"] for event in document["events"]]
            records.append((int(checkpoint["head_sequence"]), metadata, hashes))
        if not records:
            return None
        records.sort(key=lambda item: item[0])
        previous_hashes: list[str] | None = None
        previous_sequence = -1
        for sequence, metadata, hashes in records:
            if sequence == previous_sequence:
                raise ValueError("anchor store contains conflicting checkpoints at one sequence")
            if previous_hashes is not None and hashes[:len(previous_hashes)] != previous_hashes:
                raise ValueError("anchor store contains a forked checkpoint history")
            if sequence < previous_sequence or len(hashes) != sequence:
                raise ValueError("anchor store checkpoint sequence is inconsistent")
            previous_sequence = sequence
            previous_hashes = hashes
        latest = records[-1][1]
        _atomic_write(ledger_dir / "latest.json", canonical_json(latest).encode("utf-8"))
        return latest

    def publish(self, ledger_id: str, checkpoint: Mapping[str, Any],
                evidence_export: bytes | str) -> AnchorReceiptV2:
        raw = evidence_export.encode("utf-8") if isinstance(evidence_export, str) else evidence_export
        if not isinstance(raw, bytes) or len(raw) > _MAX_EXPORT_BYTES:
            raise ValueError("evidence export must be bytes within the configured size limit")
        verification = EvidenceExport.verify(raw, self.trusted_signing_keys)
        if not verification.valid:
            raise ValueError("evidence export rejected: " + "; ".join(verification.errors))
        document = json.loads(raw.decode("utf-8"))
        embedded_checkpoint = document["checkpoint"]
        if embedded_checkpoint != dict(checkpoint):
            raise ValueError("submitted checkpoint differs from the checkpoint in evidence export")
        evidence_digest = hashlib.sha256(raw).hexdigest()
        ledger_dir = self._ledger_dir(ledger_id)
        anchors_dir = ledger_dir / "anchors"
        checkpoint_hash = str(checkpoint["checkpoint_hash"])
        if not _HASH.fullmatch(checkpoint_hash):
            raise ValueError("checkpoint hash is malformed")
        with self._lock:
            latest = self._load_latest(ledger_id, ledger_dir)
            if latest is not None:
                latest_seq = int(latest["head_sequence"])
                incoming_seq = int(checkpoint["head_sequence"])
                if incoming_seq < latest_seq:
                    raise ValueError("rollback rejected: checkpoint is older than latest anchored head")
                if incoming_seq == latest_seq:
                    if checkpoint_hash != latest["checkpoint_hash"]:
                        raise ValueError("conflicting checkpoint rejected at an already anchored sequence")
                    if evidence_digest != latest["evidence_sha256"]:
                        raise ValueError("duplicate checkpoint has a different evidence export")
                    saved = self._read_json(anchors_dir / (checkpoint_hash + ".json"))
                    return AnchorReceiptV2.from_dict(saved["receipt"])
                previous_package = anchors_dir / (latest["checkpoint_hash"] + ".evidence.json")
                previous_doc = json.loads(previous_package.read_text(encoding="utf-8"))
                previous_hashes = [event["event_hash"] for event in previous_doc["events"]]
                incoming_hashes = [event["event_hash"] for event in document["events"]]
                if incoming_hashes[:len(previous_hashes)] != previous_hashes:
                    raise ValueError("history fork rejected: new export does not extend anchored history")
            receipt = AnchorReceiptV2.create(
                provider_id=self.provider_id, ledger_id=ledger_id, checkpoint=checkpoint,
                evidence_sha256=evidence_digest, signer=self.signer,
            )
            anchors_dir.mkdir(parents=True, exist_ok=True)
            record = {
                "ledger_id": ledger_id, "checkpoint": dict(checkpoint),
                "receipt": receipt.to_dict(), "evidence_sha256": evidence_digest,
                "stored_at": _now(),
            }
            _atomic_write(anchors_dir / (checkpoint_hash + ".json"),
                          canonical_json(record).encode("utf-8"))
            _atomic_write(anchors_dir / (checkpoint_hash + ".evidence.json"), raw)
            latest = {
                "ledger_id": ledger_id, "checkpoint_hash": checkpoint_hash,
                "head_sequence": checkpoint["head_sequence"], "head_hash": checkpoint["head_hash"],
                "evidence_sha256": evidence_digest, "receipt": receipt.to_dict(),
            }
            _atomic_write(ledger_dir / "latest.json", canonical_json(latest).encode("utf-8"))
            return receipt

    def latest(self, ledger_id: str) -> dict[str, Any] | None:
        ledger_dir = self._ledger_dir(ledger_id)
        with self._lock:
            return self._load_latest(ledger_id, ledger_dir)

    def recover(self, ledger_id: str, checkpoint_hash: str) -> bytes:
        if not _HASH.fullmatch(checkpoint_hash):
            raise ValueError("checkpoint hash is malformed")
        path = self._ledger_dir(ledger_id) / "anchors" / (checkpoint_hash + ".evidence.json")
        with self._lock:
            if not path.is_file():
                raise FileNotFoundError("anchored evidence package not found")
            raw = path.read_bytes()
        record = self._read_json(path.with_name(checkpoint_hash + ".json"))
        if hashlib.sha256(raw).hexdigest() != record["evidence_sha256"]:
            raise ValueError("stored evidence export digest mismatch")
        verification = EvidenceExport.verify(raw, self.trusted_signing_keys)
        if not verification.valid:
            raise ValueError(
                "stored evidence export failed verification: " + "; ".join(verification.errors)
            )
        return raw


class HTTPAnchorProvider:
    """CAL client for a separately hosted CAL-012 service."""

    def __init__(self, base_url: str, *, bearer_token: str, timeout: float = 15.0):
        parsed = urllib.parse.urlsplit(base_url)
        loopback_http = parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost", "::1"}
        if parsed.scheme != "https" and not loopback_http:
            raise ValueError("anchor service URL must use HTTPS (HTTP is allowed only on loopback)")
        if not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("anchor service URL must have a host and must not embed credentials")
        if not bearer_token:
            raise ValueError("bearer_token must not be empty")
        self.base_url = base_url.rstrip("/")
        self.bearer_token = bearer_token
        self.timeout = timeout

    def publish_evidence(self, ledger_id: str, checkpoint: Mapping[str, Any],
                         evidence_export: bytes) -> AnchorReceiptV2:
        path = "/v1/ledgers/" + urllib.parse.quote(ledger_id, safe="") + "/anchors"
        body = canonical_json({
            "checkpoint": dict(checkpoint),
            "evidence_export": base64.b64encode(evidence_export).decode("ascii"),
        }).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + path, data=body, method="POST",
            headers={"Authorization": "Bearer " + self.bearer_token,
                     "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"anchor service HTTP {exc.code}: {detail}") from exc
        return AnchorReceiptV2.from_dict(payload["receipt"])

    def latest(self, ledger_id: str) -> Mapping[str, Any] | None:
        path = "/v1/ledgers/" + urllib.parse.quote(ledger_id, safe="") + "/latest"
        return self._get(path)

    def recover(self, ledger_id: str, checkpoint_hash: str) -> bytes:
        path = ("/v1/ledgers/" + urllib.parse.quote(ledger_id, safe="")
                + "/anchors/" + urllib.parse.quote(checkpoint_hash, safe="") + "/evidence")
        payload = self._get(path)
        if payload is None:
            raise FileNotFoundError("anchored evidence package not found")
        return base64.b64decode(payload["evidence_export"], validate=True)

    def _get(self, path: str) -> dict[str, Any] | None:
        request = urllib.request.Request(
            self.base_url + path, headers={"Authorization": "Bearer " + self.bearer_token}
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
                return None if payload.get("found") is False else payload
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"anchor service HTTP {exc.code}: {detail}") from exc


def create_anchor_http_server(host: str, port: int, store: FilesystemAnchorStore,
                              *, bearer_token: str) -> ThreadingHTTPServer:
    if not bearer_token:
        raise ValueError("bearer_token must not be empty")

    class Handler(BaseHTTPRequestHandler):
        server_version = "CALAnchor/0.12"

        def _json(self, status: int, payload: Mapping[str, Any]) -> None:
            body = canonical_json(dict(payload)).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _authorized(self) -> bool:
            supplied = self.headers.get("Authorization", "")
            expected = "Bearer " + bearer_token
            if not hmac.compare_digest(supplied.encode(), expected.encode()):
                self._json(401, {"error": "unauthorized"})
                return False
            return True

        def do_GET(self) -> None:
            if self.path == "/health":
                self._json(200, {"status": "ok", "provider_id": store.provider_id})
                return
            if not self._authorized():
                return
            parts = urllib.parse.urlsplit(self.path).path.strip("/").split("/")
            try:
                if len(parts) == 4 and parts[:2] == ["v1", "ledgers"] and parts[3] == "latest":
                    result = store.latest(urllib.parse.unquote(parts[2]))
                    self._json(200, result or {"found": False})
                    return
                if (len(parts) == 6 and parts[:2] == ["v1", "ledgers"]
                        and parts[3] == "anchors" and parts[5] == "evidence"):
                    raw = store.recover(urllib.parse.unquote(parts[2]), parts[4])
                    self._json(200, {"evidence_export": base64.b64encode(raw).decode("ascii")})
                    return
                self._json(404, {"error": "not found"})
            except FileNotFoundError as exc:
                self._json(404, {"error": str(exc)})
            except (ValueError, OSError) as exc:
                self._json(400, {"error": str(exc)})

        def do_POST(self) -> None:
            if not self._authorized():
                return
            parts = urllib.parse.urlsplit(self.path).path.strip("/").split("/")
            if not (len(parts) == 4 and parts[:2] == ["v1", "ledgers"]
                    and parts[3] == "anchors"):
                self._json(404, {"error": "not found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > _MAX_EXPORT_BYTES * 2:
                    raise ValueError("request body length is invalid")
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                export = base64.b64decode(body["evidence_export"], validate=True)
                receipt = store.publish(
                    urllib.parse.unquote(parts[2]), body["checkpoint"], export
                )
                self._json(200, {"receipt": receipt.to_dict()})
            except (ValueError, KeyError, TypeError, OSError) as exc:
                self._json(400, {"error": str(exc)})

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    return ThreadingHTTPServer((host, port), Handler)


def main() -> None:
    """Start the service using environment-provided trust and key material."""
    import argparse

    parser = argparse.ArgumentParser(description="Run the CAL-012 external anchor service")
    parser.add_argument("--host", default=os.getenv("CAL_ANCHOR_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("CAL_ANCHOR_PORT", "8765")))
    args = parser.parse_args()
    root = Path(os.environ["CAL_ANCHOR_ROOT"])
    provider_id = os.environ["CAL_ANCHOR_PROVIDER_ID"]
    bearer = os.environ["CAL_ANCHOR_BEARER_TOKEN"]
    private_seed = base64.b64decode(os.environ["CAL_ANCHOR_PRIVATE_KEY_B64"], validate=True)
    trusted_raw = json.loads(os.environ["CAL_ANCHOR_TRUSTED_KEYS_JSON"])
    trusted = {key: base64.b64decode(value, validate=True) for key, value in trusted_raw.items()}
    signer = Ed25519Signer.from_private_bytes(private_seed)
    store = FilesystemAnchorStore(root, provider_id=provider_id, signer=signer,
                                  trusted_signing_keys=trusted)
    server = create_anchor_http_server(args.host, args.port, store, bearer_token=bearer)
    print(f"CAL anchor service listening on {args.host}:{args.port} as {provider_id}")
    server.serve_forever()


if __name__ == "__main__":
    main()
