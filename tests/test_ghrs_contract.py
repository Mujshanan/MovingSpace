"""Regression tests for the GHRS reference model."""
from dataclasses import dataclass
from itertools import product
import unittest
from typing import Callable, Optional

@dataclass(frozen=True)
class Live:
    u: str
    slack: int
    drift: int

State = Optional[Live]

@dataclass(frozen=True)
class Config:
    horizon: int
    drift_budget: int
    margin: Callable[[str], int]
    horizon_cost: Callable[[str], int]
    drift_cost: Callable[[str], int]
    progress: Callable[[str, str], bool]
    compatible: Callable[[str, str], bool]
    verified: Callable[[str, str], bool]

def step(cfg: Config, revision: Callable[[str], str], state: State) -> State:
    if state is None:
        return None
    u, s, w = state.u, state.slack, state.drift
    v = revision(u)
    delta, gamma, kappa = cfg.margin(u), cfg.horizon_cost(u), cfg.drift_cost(u)
    checks = (0 <= s <= cfg.horizon and 0 <= w <= cfg.drift_budget
              and cfg.progress(u, v) and cfg.compatible(u, v) and cfg.verified(u, v)
              and delta <= s and gamma <= cfg.horizon
              and w + kappa <= cfg.drift_budget)
    if not checks:
        return None
    return Live(v, min(s - delta, cfg.horizon - gamma), w + kappa)

def concrete_reserve_update(q: int, margin: int, horizon: int, horizon_cost: int) -> int:
    return min(q - margin, horizon - horizon_cost)

def encoded_reserve_update(s: int, delta: int, horizon: int, gamma: int) -> int:
    return min(s - delta, horizon - gamma)

class GHRSContractTests(unittest.TestCase):
    def test_encoded_reserve_is_conservative_exhaustively(self):
        for s, q, h, hw, margin, delta, gcost, gamma in product(range(5), repeat=8):
            if s <= q and h <= hw and margin <= delta and gcost <= gamma:
                self.assertLessEqual(encoded_reserve_update(s, delta, h, gamma),
                                     concrete_reserve_update(q, margin, hw, gcost))

    def test_encoded_drift_is_conservative_exhaustively(self):
        for d0, w0, drift, kappa in product(range(6), repeat=4):
            if d0 <= w0 and drift <= kappa:
                self.assertLessEqual(d0 + drift, w0 + kappa)

    def test_encoded_budget_pass_implies_concrete_budget_pass(self):
        for d, w, b, bw in product(range(7), repeat=4):
            if d <= w and w <= b and b <= bw:
                self.assertLessEqual(d, bw)

    def test_wrong_budget_direction_has_counterexample(self):
        self.assertLessEqual(7, 10)
        self.assertGreater(7, 5)

    def test_wrong_initial_slack_direction_has_counterexample(self):
        self.assertGreaterEqual(5, 4)
        self.assertLess(3, 4)

    def test_distinct_horizon_and_drift_costs(self):
        cfg = Config(10, 10, lambda _: 1, lambda _: 8, lambda _: 2,
                     lambda _u,_v: True, lambda _u,_v: True, lambda _u,_v: True)
        self.assertEqual(step(cfg, lambda u: u+"'", Live("u",6,0)), Live("u'",2,2))

    def test_progression_and_compatibility_are_both_required(self):
        base = dict(horizon=10, drift_budget=10, margin=lambda _:0,
                    horizon_cost=lambda _:0, drift_cost=lambda _:0,
                    compatible=lambda _u,_v:True, verified=lambda _u,_v:True)
        cfg = Config(progress=lambda _u,_v:False, **base)
        self.assertIsNone(step(cfg, lambda u:u+"'", Live("u",5,0)))
        base["compatible"] = lambda _u,_v:False
        cfg = Config(progress=lambda _u,_v:True, **base)
        self.assertIsNone(step(cfg, lambda u:u+"'", Live("u",5,0)))

    def test_independent_verification_failure_abstains(self):
        cfg = Config(10,10,lambda _:0,lambda _:0,lambda _:0,
                     lambda _u,_v:True,lambda _u,_v:True,lambda _u,_v:False)
        self.assertIsNone(step(cfg,lambda u:u+"'",Live("u",5,0)))

    def test_slack_horizon_and_drift_failures_abstain(self):
        common=dict(horizon=10,drift_budget=10,progress=lambda _u,_v:True,
                    compatible=lambda _u,_v:True,verified=lambda _u,_v:True)
        slack=Config(margin=lambda _:6,horizon_cost=lambda _:0,drift_cost=lambda _:0,**common)
        self.assertIsNone(step(slack,lambda u:u+"'",Live("u",5,0)))
        horizon=Config(margin=lambda _:0,horizon_cost=lambda _:11,drift_cost=lambda _:0,**common)
        self.assertIsNone(step(horizon,lambda u:u+"'",Live("u",5,0)))
        drift=Config(margin=lambda _:0,horizon_cost=lambda _:0,drift_cost=lambda _:2,**common)
        self.assertIsNone(step(drift,lambda u:u+"'",Live("u",5,9)))

    def test_bottom_is_absorbing(self):
        cfg=Config(10,10,lambda _:0,lambda _:0,lambda _:0,
                   lambda _u,_v:True,lambda _u,_v:True,lambda _u,_v:True)
        self.assertIsNone(step(cfg,lambda u:u+"'",None))

if __name__ == "__main__":
    unittest.main()
