"""Exhaustive finite-path checks for the GHRS capped-slack threshold."""
from itertools import product
import unittest
from benchmarks.ghrs_capped_slack import (
    PathCosts, cap_feasible, drift_requirement, minimum_initial_slack,
    slack_trace, survives,
)

class CappedSlackThresholdTests(unittest.TestCase):
    def test_exact_threshold_feasibility_exhaustively(self):
        for m in range(1, 5):
            for deltas in product(range(3), repeat=m):
                for gammas in product(range(4), repeat=m):
                    costs = PathCosts(deltas, gammas, (0,) * m)
                    threshold = minimum_initial_slack(5, costs)
                    if threshold is not None:
                        self.assertEqual(threshold, sum(deltas))
                        self.assertTrue(survives(threshold, 5, costs))

    def test_any_smaller_initial_slack_fails_at_final_step(self):
        for m in range(1, 5):
            for deltas in product(range(3), repeat=m):
                for gammas in product(range(4), repeat=m):
                    costs = PathCosts(deltas, gammas, (0,) * m)
                    threshold = sum(deltas)
                    for s0 in range(threshold):
                        self.assertLess(slack_trace(s0, 5, costs)[-1], 0)

    def test_cap_infeasibility_cannot_be_repaired_by_more_initial_slack(self):
        cases = [
            (5, PathCosts((0, 3), (4, 0), (0, 0))),
            (5, PathCosts((1, 2, 0), (4, 3, 0), (0, 0, 0))),
        ]
        for horizon, costs in cases:
            self.assertFalse(cap_feasible(horizon, costs))
            self.assertIsNone(minimum_initial_slack(horizon, costs))
            for s0 in range(20):
                self.assertTrue(any(s < 0 for s in slack_trace(s0, horizon, costs)[1:]))

    def test_ordering_can_change_survival_with_same_total_cost(self):
        horizon, s0 = 10, 6
        a = PathCosts((4, 1), (1, 8), (1, 8))
        b = PathCosts((1, 4), (8, 1), (8, 1))
        self.assertTrue(survives(s0, horizon, a))
        self.assertFalse(survives(s0, horizon, b))
        self.assertEqual(a.total_delta, b.total_delta)
        self.assertEqual(a.total_drift, b.total_drift)

    def test_three_cost_model_keeps_horizon_and_drift_separate(self):
        costs = PathCosts((1, 2), (8, 1), (2, 4))
        self.assertEqual(slack_trace(6, 10, costs), (6, 2, 0))
        self.assertEqual(drift_requirement(3, costs), 9)
        self.assertNotEqual(sum(costs.gamma), costs.total_drift)

    def test_cost_vectors_must_be_nonnegative_and_aligned(self):
        with self.assertRaises(ValueError):
            PathCosts((1,), (1, 2), (0,))
        with self.assertRaises(ValueError):
            PathCosts((-1,), (0,), (0,))

if __name__ == "__main__":
    unittest.main(verbosity=2)
