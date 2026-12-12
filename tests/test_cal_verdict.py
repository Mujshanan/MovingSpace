from itertools import product

import pytest

from cal.verdict import (
    CheckStatus,
    GateDecision,
    GatePremises,
    resolve_gate,
)


def premises(*, applicable=True, complete=True, reset=False):
    return GatePremises(
        scope_id="test-scope",
        applicable=applicable,
        evidence_complete=complete,
        reset_required=reset,
    )


def test_empty_check_set_abstains_even_with_complete_premises():
    result = resolve_gate(premises(), ())
    assert result.decision is GateDecision.ABSTAIN
    assert result.reason_code == "CHECK_SET_EMPTY_OR_INVALID"


def test_all_ok_passes():
    result = resolve_gate(premises(), (CheckStatus.OK, CheckStatus.OK))
    assert result.decision is GateDecision.PASS


def test_violation_fails():
    result = resolve_gate(premises(), (CheckStatus.OK, CheckStatus.VIOLATED))
    assert result.decision is GateDecision.FAIL


def test_indeterminate_abstains_over_violation_and_reset():
    result = resolve_gate(
        premises(reset=True),
        (CheckStatus.VIOLATED, CheckStatus.INDETERMINATE),
    )
    assert result.decision is GateDecision.ABSTAIN


def test_reset_precedes_violation():
    result = resolve_gate(
        premises(reset=True),
        (CheckStatus.VIOLATED,),
    )
    assert result.decision is GateDecision.GHRS_RESET


@pytest.mark.parametrize(
    ("input_premises", "expected"),
    [
        (premises(applicable=False), GateDecision.ABSTAIN),
        (premises(complete=False), GateDecision.ABSTAIN),
        (None, GateDecision.ABSTAIN),
        (GatePremises("", True, True), GateDecision.ABSTAIN),
        (GatePremises("scope", 1, True), GateDecision.ABSTAIN),
        (GatePremises("scope", True, True, reset_required=1), GateDecision.ABSTAIN),
    ],
)
def test_invalid_or_inapplicable_premises_fail_closed(input_premises, expected):
    assert resolve_gate(input_premises, (CheckStatus.OK,)).decision is expected


def test_unknown_check_status_abstains():
    result = resolve_gate(premises(), (CheckStatus.OK, "PASS"))
    assert result.decision is GateDecision.ABSTAIN
    assert result.reason_code == "CHECK_STATUS_INVALID"


def test_non_tuple_check_collection_abstains():
    assert resolve_gate(premises(), [CheckStatus.OK]).decision is GateDecision.ABSTAIN


def test_precedence_exhaustive_for_all_check_combinations():
    statuses = tuple(CheckStatus)
    for count in range(1, 4):
        for checks in product(statuses, repeat=count):
            for reset in (False, True):
                result = resolve_gate(premises(reset=reset), checks)
                if CheckStatus.INDETERMINATE in checks:
                    expected = GateDecision.ABSTAIN
                elif reset:
                    expected = GateDecision.GHRS_RESET
                elif CheckStatus.VIOLATED in checks:
                    expected = GateDecision.FAIL
                else:
                    expected = GateDecision.PASS
                assert result.decision is expected


def test_deterministic_for_identical_inputs():
    p = premises(reset=True)
    checks = (CheckStatus.VIOLATED, CheckStatus.OK)
    assert resolve_gate(p, checks) == resolve_gate(p, checks)
