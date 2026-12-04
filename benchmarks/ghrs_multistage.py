"""GHRS multi-stage transition contract reference model.

The model separates declared stage progression from representation/formulation
identity and physical/configuration coordinates. Failed proposals may be
rejected recoverably; mandatory failures enter absorbing abstention.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet


@dataclass(frozen=True)
class WorkflowState:
    representation_id: str
    formulation_id: str
    stage: int
    load: tuple[float, ...] = ()
    parameters: tuple[float, ...] = ()

    def __post_init__(self) -> None:
        if self.stage < 0:
            raise ValueError("stage must be nonnegative")


@dataclass(frozen=True)
class GateReport:
    admissibility: bool
    progression: bool
    compatibility: bool
    evidence: bool
    reserve_slack: bool
    horizon_cap: bool
    drift_budget: bool

    @property
    def failures(self) -> FrozenSet[str]:
        return frozenset(
            name for name, passed in (
                ("admissibility", self.admissibility),
                ("progression", self.progression),
                ("compatibility", self.compatibility),
                ("evidence", self.evidence),
                ("reserve_slack", self.reserve_slack),
                ("horizon_cap", self.horizon_cap),
                ("drift_budget", self.drift_budget),
            ) if not passed
        )

    @property
    def passed(self) -> bool:
        return not self.failures


class Disposition(str, Enum):
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    ABSTAINED = "abstained"


@dataclass(frozen=True)
class KernelState:
    current: WorkflowState | None
    abstained: bool = False
    first_failure_index: int | None = None
    failure_categories: FrozenSet[str] = frozenset()

    def __post_init__(self) -> None:
        if self.abstained and self.current is not None:
            raise ValueError("abstained state cannot retain a live current state")
        if self.first_failure_index is not None and self.first_failure_index < 0:
            raise ValueError("failure index must be nonnegative")


@dataclass(frozen=True)
class TransitionResult:
    state: KernelState
    disposition: Disposition
    failures: FrozenSet[str]


def stage_progression(previous: WorkflowState, proposed: WorkflowState) -> bool:
    """Declared workflow stage is monotone; load/parameters may be non-monotone."""
    return previous.stage <= proposed.stage


def evaluate_candidate(
    state: KernelState,
    proposed: WorkflowState,
    gates: GateReport,
    *,
    mandatory_failure: bool,
    step_index: int,
) -> TransitionResult:
    """Evaluate one proposal without conflating rejection and fatal abstention."""
    if state.abstained:
        return TransitionResult(state, Disposition.ABSTAINED, state.failure_categories)
    if state.current is None:
        raise ValueError("a live kernel state requires a current workflow state")
    if step_index < 0:
        raise ValueError("step_index must be nonnegative")

    if gates.passed:
        return TransitionResult(KernelState(proposed), Disposition.ACCEPTED, frozenset())
    if mandatory_failure:
        failed = gates.failures
        return TransitionResult(
            KernelState(None, True, step_index, failed),
            Disposition.ABSTAINED,
            failed,
        )
    return TransitionResult(state, Disposition.REJECTED, gates.failures)
