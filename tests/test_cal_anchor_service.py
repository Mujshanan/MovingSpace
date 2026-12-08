import json
import threading

import pytest

from cal import (
    Ed25519Signer, EvidenceExport, EvidenceLedger, LedgerCheckpoint, append_key_rotation,
)
from cal.anchor_service import (
    FilesystemAnchorStore, HTTPAnchorProvider, create_anchor_http_server,
    verify_anchor_receipt_v2,
)


def trusted(signer):
    return {signer.key_id: signer.public_key_bytes}


def build_history(path, signer, count, *, alternate=False):
    ledger = EvidenceLedger(path)
    checkpoints = []
    for index in range(count):
        ledger.append(
            event_type="benchmark.event",
            aggregate_id="case-1",
            payload={"index": index, "alternate": alternate},
        )
        checkpoint = LedgerCheckpoint.create(ledger, signer)
        checkpoints.append((checkpoint, EvidenceExport.create(ledger, checkpoint)))
    ledger.close()
    return checkpoints


def store(tmp_path, signer, provider):
    return FilesystemAnchorStore(
        tmp_path, provider_id="test-anchor", signer=provider,
        trusted_signing_keys=trusted(signer),
    )


def test_anchor_publishes_signed_receipt_and_recovers_evidence(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 2)[-1]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    receipt = anchor.publish("project-42", checkpoint.to_dict(), package)
    valid, errors = verify_anchor_receipt_v2(
        receipt, trusted(provider), ledger_id="project-42",
        checkpoint=checkpoint.to_dict(),
        evidence_sha256=receipt.evidence_sha256,
    )
    assert valid, errors
    assert anchor.recover("project-42", checkpoint.checkpoint_hash) == package
    assert anchor.latest("project-42")["checkpoint_hash"] == checkpoint.checkpoint_hash


def test_exact_duplicate_publication_is_idempotent(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 1)[0]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    first = anchor.publish("ledger-A", checkpoint.to_dict(), package)
    second = anchor.publish("ledger-A", checkpoint.to_dict(), package)
    assert first == second


def test_older_checkpoint_is_rejected_as_rollback(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    first, second = build_history(tmp_path / "source.sqlite", cal_signer, 2)
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    anchor.publish("ledger-A", second[0].to_dict(), second[1])
    # The head is reconstructed from retained signed records if the pointer is lost.
    (anchor._ledger_dir("ledger-A") / "latest.json").unlink()
    with pytest.raises(ValueError, match="rollback rejected"):
        anchor.publish("ledger-A", first[0].to_dict(), first[1])


def test_same_sequence_fork_is_rejected(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    original = build_history(tmp_path / "source-a.sqlite", cal_signer, 1)[0]
    fork = build_history(tmp_path / "source-b.sqlite", cal_signer, 1, alternate=True)[0]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    anchor.publish("ledger-A", original[0].to_dict(), original[1])
    with pytest.raises(ValueError, match="conflicting checkpoint"):
        anchor.publish("ledger-A", fork[0].to_dict(), fork[1])


def test_new_checkpoint_must_extend_previous_event_history(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    original = build_history(tmp_path / "source-a.sqlite", cal_signer, 1)[0]
    forked = build_history(tmp_path / "source-b.sqlite", cal_signer, 2, alternate=True)[-1]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    anchor.publish("ledger-A", original[0].to_dict(), original[1])
    with pytest.raises(ValueError, match="history fork"):
        anchor.publish("ledger-A", forked[0].to_dict(), forked[1])


def test_newer_checkpoint_must_preserve_all_anchored_events(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    history = build_history(tmp_path / "source.sqlite", cal_signer, 2)
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    anchor.publish("ledger-A", history[0][0].to_dict(), history[0][1])
    # A validly signed but unrelated sequence-2 export is rejected as a fork.
    unrelated = build_history(tmp_path / "other.sqlite", cal_signer, 2, alternate=True)[-1]
    with pytest.raises(ValueError, match="history fork"):
        anchor.publish("ledger-A", unrelated[0].to_dict(), unrelated[1])


def test_tampered_export_and_mismatched_checkpoint_are_rejected(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 1)[0]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    doc = json.loads(package)
    doc["events"][0]["payload"]["index"] = 99
    tampered = json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    with pytest.raises(ValueError, match="evidence export rejected"):
        anchor.publish("ledger-A", checkpoint.to_dict(), tampered)
    with pytest.raises(ValueError, match="differs"):
        altered = checkpoint.to_dict()
        altered["head_hash"] = "f" * 64
        anchor.publish("ledger-A", altered, package)


def test_anchor_survives_store_restart_and_recovers_package(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 2)[-1]
    first = store(tmp_path / "anchor", cal_signer, provider)
    first.publish("ledger-A", checkpoint.to_dict(), package)
    restarted = store(tmp_path / "anchor", cal_signer, provider)
    assert restarted.latest("ledger-A")["head_sequence"] == 2
    assert restarted.recover("ledger-A", checkpoint.checkpoint_hash) == package


def test_namespace_and_unknown_checkpoint_are_rejected(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    with pytest.raises(ValueError, match="ledger_id"):
        anchor.latest("../escape")
    with pytest.raises(FileNotFoundError):
        anchor.recover("ledger-A", "a" * 64)


def test_concurrent_conflicting_publications_have_one_winner(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    one = build_history(tmp_path / "one.sqlite", cal_signer, 1)[0]
    two = build_history(tmp_path / "two.sqlite", cal_signer, 1, alternate=True)[0]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    barrier = threading.Barrier(2)
    outcomes = []

    def publish(item):
        barrier.wait()
        try:
            anchor.publish("ledger-A", item[0].to_dict(), item[1])
            outcomes.append("accepted")
        except ValueError:
            outcomes.append("rejected")

    threads = [threading.Thread(target=publish, args=(item,)) for item in (one, two)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(outcomes) == ["accepted", "rejected"]


def test_http_client_authentication_publish_latest_and_recovery(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 1)[0]
    anchor_store = store(tmp_path / "anchor", cal_signer, provider)
    server = create_anchor_http_server("127.0.0.1", 0, anchor_store, bearer_token="test-token")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_address[1]}"
        client = HTTPAnchorProvider(base_url, bearer_token="test-token")
        receipt = client.publish_evidence("ledger-A", checkpoint.to_dict(), package)
        assert receipt.checkpoint_hash == checkpoint.checkpoint_hash
        assert client.latest("ledger-A")["checkpoint_hash"] == checkpoint.checkpoint_hash
        assert client.recover("ledger-A", checkpoint.checkpoint_hash) == package
        unauthorized = HTTPAnchorProvider(base_url, bearer_token="wrong-token")
        with pytest.raises(RuntimeError, match="HTTP 401"):
            unauthorized.latest("ledger-A")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_receipt_binds_namespace_checkpoint_and_evidence_digest(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 1)[0]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    receipt = anchor.publish("ledger-A", checkpoint.to_dict(), package)
    assert verify_anchor_receipt_v2(
        receipt, trusted(provider), ledger_id="ledger-A", checkpoint=checkpoint.to_dict()
    )[0]
    assert not verify_anchor_receipt_v2(
        receipt, trusted(provider), ledger_id="ledger-B", checkpoint=checkpoint.to_dict()
    )[0]
    assert not verify_anchor_receipt_v2(
        receipt, trusted(provider), ledger_id="ledger-A",
        checkpoint=checkpoint.to_dict(), evidence_sha256="0" * 64,
    )[0]


def test_anchor_accepts_export_with_signed_cal_key_rotation(tmp_path):
    old, new, provider = Ed25519Signer.generate(), Ed25519Signer.generate(), Ed25519Signer.generate()
    ledger = EvidenceLedger(tmp_path / "rotated.sqlite")
    ledger.append(event_type="before-rotation", aggregate_id="a", payload={"v": 1})
    append_key_rotation(ledger, old, new)
    ledger.append(event_type="after-rotation", aggregate_id="a", payload={"v": 2})
    checkpoint = LedgerCheckpoint.create(ledger, new)
    package = EvidenceExport.create(ledger, checkpoint)
    ledger.close()
    anchor = FilesystemAnchorStore(
        tmp_path / "anchor", provider_id="test-anchor", signer=provider,
        trusted_signing_keys=trusted(old),
    )
    receipt = anchor.publish("rotated-ledger", checkpoint.to_dict(), package)
    assert receipt.head_sequence == 3
    assert anchor.recover("rotated-ledger", checkpoint.checkpoint_hash) == package


def test_recovery_detects_modified_retained_export(tmp_path):
    cal_signer, provider = Ed25519Signer.generate(), Ed25519Signer.generate()
    checkpoint, package = build_history(tmp_path / "source.sqlite", cal_signer, 1)[0]
    anchor = store(tmp_path / "anchor", cal_signer, provider)
    anchor.publish("ledger-A", checkpoint.to_dict(), package)
    export_path = (
        anchor._ledger_dir("ledger-A") / "anchors"
        / (checkpoint.checkpoint_hash + ".evidence.json")
    )
    export_path.write_bytes(package + b" ")
    with pytest.raises(ValueError, match="digest mismatch"):
        anchor.recover("ledger-A", checkpoint.checkpoint_hash)
