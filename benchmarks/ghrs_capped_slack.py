"""Executable finite-path GHRS capped-slack reference model.

Integer resources are used for exhaustive regression checks. This model
complements, but does not replace, the real-valued Lean theorem.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PathCosts:
    delta: tuple[int, ...]
    gamma: tuple[int, ...]
    kappa: tuple[int, ...]

    def __post_init__(self) -> None:
        if not (len(self.delta) == len(self.gamma) == len(self.kappa)):
            raise ValueError("delta, gamma, and kappa must have equal lengths")
        if any(x < 0 for x in (*self.delta, *self.gamma, *self.kappa)):
            raise ValueError("all resource costs must be nonnegative")

    @property
    def total_delta(self) -> int:
        return sum(self.delta)

    @property
    def total_drift(self) -> int:
        return sum(self.kappa)


def slack_trace(s0: int, horizon: int, costs: PathCosts) -> tuple[int, ...]:
    if horizon < 0 or s0 < 0:
        raise ValueError("horizon and initial slack must be nonnegative")
    slack = s0
    trace = [slack]
    for delta, gamma in zip(costs.delta, costs.gamma, strict=True):
        slack = min(slack - delta, horizon - gamma)
        trace.append(slack)
    return tuple(trace)


def cap_feasible(horizon: int, costs: PathCosts) -> bool:
    """Check gamma_i + sum(delta_j, i < j <= k) <= H for every i <= k."""
    m = len(costs.delta)
    return all(
        costs.gamma[i] + sum(costs.delta[i + 1 : k + 1]) <= horizon
        for i in range(m)
        for k in range(i, m)
    )


def minimum_initial_slack(horizon: int, costs: PathCosts) -> Optional[int]:
    """Return exact minimum, or None when no initial slack can survive."""
    threshold = costs.total_delta
    if threshold > horizon or not cap_feasible(horizon, costs):
        return None
    return threshold


def drift_requirement(w0: int, costs: PathCosts) -> int:
    if w0 < 0:
        raise ValueError("initial drift must be nonnegative")
    return w0 + costs.total_drift


def survives(s0: int, horizon: int, costs: PathCosts) -> bool:
    return all(value >= 0 for value in slack_trace(s0, horizon, costs)[1:])
