import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from cal import EvidenceLedger
from cal.ledger import DuplicateLedgerEvent


def test_append_persists_across_close_and_reopen(tmp_path):
    path = tmp_path / "evidence.sqlite"
    with EvidenceLedger(path) as ledger:
        first = ledger.append(
            event_type="task.created",
            aggregate_id="task-1",
            payload={"inputs": {"load": 12.5}, "version": "v1"},
        )
        second = ledger.append(
            event_type="task.verified",
            aggregate_id="task-1",
            payload={"verdict": "PASS", "evidence_hash": "abc"},
        )
        assert second.sequence == first.sequence + 1
        assert second.previous_hash == first.event_hash

    with EvidenceLedger(path) as reopened:
        events = reopened.replay()
        assert [event.event_type for event in events] == [
            "task.created", "task.verified"
        ]
        assert reopened.verify().valid




def test_append_once_identity_must_be_bound_to_payload(tmp_path):
    with EvidenceLedger(tmp_path / "single-use-binding.sqlite") as ledger:
        with pytest.raises(ValueError, match="unique_fields must exactly match"):
            ledger.append_once(
                event_type="cal.certificate.transfer.accepted",
                aggregate_id="project-atomic",
                payload={"source_certificate_hash": "a" * 64, "crt_decision_hash": "b" * 64},
                unique_fields={
                    "source_certificate_hash": "c" * 64,
                    "crt_decision_hash": "b" * 64,
                },
            )
        assert ledger.replay() == ()
        assert ledger.verify().valid


def test_append_once_is_atomic_across_concurrent_connections(tmp_path):
    path = tmp_path / "single-use.sqlite"
    with EvidenceLedger(path):
        pass
    barrier = Barrier(2)

    def attempt():
        with EvidenceLedger(path) as ledger:
            barrier.wait()
            try:
                ledger.append_once(
                    event_type="cal.certificate.transfer.accepted",
                    aggregate_id="project-atomic",
                    payload={"source_certificate_hash": "a" * 64, "crt_decision_hash": "b" * 64},
                    unique_fields={
                        "source_certificate_hash": "a" * 64,
                        "crt_decision_hash": "b" * 64,
                    },
                )
                return "accepted"
            except DuplicateLedgerEvent:
                return "duplicate"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _: attempt(), range(2)))

    assert sorted(outcomes) == ["accepted", "duplicate"]
    with EvidenceLedger(path) as ledger:
        events = ledger.replay()
        assert len(events) == 1
        assert ledger.verify().valid

def test_replay_can_filter_by_aggregate(tmp_path):
    with EvidenceLedger(tmp_path / "evidence.sqlite") as ledger:
        ledger.append(event_type="a", aggregate_id="task-a", payload={"n": 1})
        ledger.append(event_type="b", aggregate_id="task-b", payload={"n": 2})
        ledger.append(event_type="c", aggregate_id="task-a", payload={"n": 3})
        assert [event.sequence for event in ledger.replay(aggregate_id="task-a")] == [1, 3]


def test_ordinary_sql_update_and_delete_are_rejected(tmp_path):
    path = tmp_path / "evidence.sqlite"
    with EvidenceLedger(path) as ledger:
        ledger.append(event_type="created", aggregate_id="task-1", payload={"x": 1})
        with pytest.raises(sqlite3.IntegrityError):
            ledger._connection.execute(
                "UPDATE ledger_events SET payload_json = '{}' WHERE sequence = 1"
            )
        with pytest.raises(sqlite3.IntegrityError):
            ledger._connection.execute("DELETE FROM ledger_events WHERE sequence = 1")


def test_payload_tampering_is_detected_even_if_trigger_is_bypassed(tmp_path):
    path = tmp_path / "evidence.sqlite"
    with EvidenceLedger(path) as ledger:
        ledger.append(event_type="created", aggregate_id="task-1", payload={"x": 1})
        ledger._connection.execute("DROP TRIGGER ledger_events_no_update")
        ledger._connection.execute(
            "UPDATE ledger_events SET payload_json = '{\"x\":2}' WHERE sequence = 1"
        )
        result = ledger.verify()
        assert not result.valid
        assert any("hash mismatch" in error for error in result.errors)


def test_deleted_tail_is_detected_by_persisted_head(tmp_path):
    path = tmp_path / "evidence.sqlite"
    with EvidenceLedger(path) as ledger:
        ledger.append(event_type="created", aggregate_id="task-1", payload={"x": 1})
        ledger._connection.execute("DROP TRIGGER ledger_events_no_delete")
        ledger._connection.execute("DELETE FROM ledger_events WHERE sequence = 1")
        result = ledger.verify()
        assert not result.valid
        assert any("head" in error for error in result.errors)


def test_failed_append_does_not_advance_ledger_head(tmp_path):
    with EvidenceLedger(tmp_path / "evidence.sqlite") as ledger:
        with pytest.raises(ValueError):
            ledger.append(event_type="bad", aggregate_id="task-1", payload={"x": float("nan")})
        assert ledger.replay() == ()
        assert ledger.verify().valid


def test_sequence_and_hash_chain_detect_middle_event_removal(tmp_path):
    path = tmp_path / "evidence.sqlite"
    with EvidenceLedger(path) as ledger:
        for number in range(3):
            ledger.append(
                event_type="event",
                aggregate_id="task-1",
                payload={"number": number},
            )
        ledger._connection.execute("DROP TRIGGER ledger_events_no_delete")
        ledger._connection.execute("DELETE FROM ledger_events WHERE sequence = 2")
        result = ledger.verify()
        assert not result.valid
        assert any("sequence gap" in error for error in result.errors)


def test_schema_version_is_checked(tmp_path):
    path = tmp_path / "evidence.sqlite"
    with EvidenceLedger(path) as ledger:
        ledger._connection.execute("PRAGMA user_version = 99")
    with pytest.raises(RuntimeError):
        EvidenceLedger(path)
