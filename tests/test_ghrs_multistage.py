"""Regression tests for GHRS multi-stage governance semantics."""
from __future__ import annotations

import unittest

from benchmarks.ghrs_multistage import (
    Disposition, GateReport, KernelState, WorkflowState,
    evaluate_candidate, stage_progression,
)


class MultiStageGovernanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.initial = WorkflowState("mesh-A", "joint", 0, (0.0,), (1.0,))
        self.live = KernelState(self.initial)
        self.all_pass = GateReport(True, True, True, True, True, True, True)

    def test_nonmonotone_load_and_parameters_do_not_break_stage_progression(self) -> None:
        proposed = WorkflowState("mesh-A", "joint", 1, (-2.0,), (0.25,))
        self.assertTrue(stage_progression(self.initial, proposed))
        result = evaluate_candidate(self.live, proposed, self.all_pass,
                                    mandatory_failure=True, step_index=0)
        self.assertEqual(result.disposition, Disposition.ACCEPTED)
        self.assertEqual(result.state.current, proposed)

    def test_stage_regression_is_rejected_by_progression_gate(self) -> None:
        earlier = WorkflowState("mesh-A", "joint", 2)
        self.assertFalse(stage_progression(earlier, self.initial))

    def test_formulation_switch_requires_compatibility_gate(self) -> None:
        proposed = WorkflowState("basis-B", "sequential", 1, (1.0,), (2.0,))
        gates = GateReport(True, True, False, True, True, True, True)
        result = evaluate_candidate(self.live, proposed, gates,
                                    mandatory_failure=False, step_index=1)
        self.assertEqual(result.disposition, Disposition.REJECTED)
        self.assertEqual(result.state, self.live)
        self.assertEqual(result.failures, frozenset({"compatibility"}))

    def test_candidate_rejection_is_recoverable(self) -> None:
        bad = GateReport(True, True, True, False, True, True, True)
        rejected = evaluate_candidate(self.live, WorkflowState("mesh-B", "rom", 1), bad,
                                      mandatory_failure=False, step_index=3)
        self.assertEqual(rejected.disposition, Disposition.REJECTED)
        self.assertEqual(rejected.state, self.live)
        accepted = evaluate_candidate(rejected.state, WorkflowState("mesh-A", "joint", 1),
                                      self.all_pass, mandatory_failure=True, step_index=3)
        self.assertEqual(accepted.disposition, Disposition.ACCEPTED)

    def test_mandatory_failure_records_all_causes_and_index(self) -> None:
        bad = GateReport(False, True, False, False, True, False, True)
        result = evaluate_candidate(self.live, WorkflowState("mesh-B", "rom", 1), bad,
                                    mandatory_failure=True, step_index=4)
        self.assertEqual(result.disposition, Disposition.ABSTAINED)
        self.assertIsNone(result.state.current)
        self.assertEqual(result.state.first_failure_index, 4)
        self.assertEqual(result.failures,
                         frozenset({"admissibility", "compatibility", "evidence", "horizon_cap"}))

    def test_abstention_is_absorbing(self) -> None:
        bad = GateReport(False, True, True, True, True, True, True)
        stopped = evaluate_candidate(self.live, WorkflowState("mesh-A", "joint", 1), bad,
                                     mandatory_failure=True, step_index=2).state
        attempted = evaluate_candidate(stopped, WorkflowState("mesh-C", "joint", 9),
                                       self.all_pass, mandatory_failure=False, step_index=3)
        self.assertEqual(attempted.disposition, Disposition.ABSTAINED)
        self.assertEqual(attempted.state, stopped)

    def test_gate_report_preserves_simultaneous_failure_categories(self) -> None:
        report = GateReport(False, False, True, False, False, True, False)
        self.assertEqual(report.failures,
                         frozenset({"admissibility", "progression", "evidence",
                                    "reserve_slack", "drift_budget"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
