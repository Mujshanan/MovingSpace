"""Small deterministic CAL orchestration kernel; adapters remain explicit."""
from __future__ import annotations

import collections.abc
import json
from dataclasses import dataclass
from typing import Any, Protocol

from .contracts import (
    ExecutionResult,
    ExecutionStatus,
    RunRecord,
    TaskSpec,
    Verdict,
    VerificationResult,
    content_hash,
)


Handler = collections.abc.Callable[
    [collections.abc.Mapping[str, Any]],
    collections.abc.Mapping[str, Any],
]


class Verifier(Protocol):
    verifier_id: str

    def verify(
        self,
        task: TaskSpec,
        output: collections.abc.Mapping[str, Any],
    ) -> VerificationResult: ...


@dataclass(slots=True)
class RegistryExecutor:
    """Executes only explicitly registered operations; never evaluates user code."""

    handlers: dict[str, Handler]

    def execute(self, task: TaskSpec) -> ExecutionResult:
        handler = self.handlers.get(task.operation)
        if handler is None:
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                error_code="OPERATION_NOT_REGISTERED",
                error_message=f"No handler registered for operation '{task.operation}'",
            )
        try:
            output = handler(task.inputs)
            if not isinstance(output, collections.abc.Mapping):
                raise TypeError("operation handler must return a mapping")
            content_hash(dict(output))
            detached = json.loads(json.dumps(dict(output), allow_nan=False))
            return ExecutionResult(status=ExecutionStatus.SUCCEEDED, output=detached)
        except Exception as exc:  # noqa: BLE001 - isolate arbitrary registered adapter failures
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                error_code="OPERATION_FAILED",
                error_message=f"{type(exc).__name__}: {exc}",
            )


class CALEngine:
    def __init__(self, executor: RegistryExecutor):
        self._executor = executor

    def run(self, task: TaskSpec, verifier: Verifier | None) -> RunRecord:
        execution = self._executor.execute(task)
        if execution.status is not ExecutionStatus.SUCCEEDED:
            verification = VerificationResult(
                verdict=Verdict.ABSTAIN,
                verifier_id="cal.kernel",
                reason="Execution did not succeed; no verification was attempted.",
                evidence={
                    "execution_status": execution.status.value,
                    "error_code": execution.error_code or "UNKNOWN",
                },
            )
            return RunRecord(task.task_id, task.input_hash, execution, verification, None)

        output = execution.output or {}
        output_hash = content_hash(dict(output))
        if verifier is None:
            verification = VerificationResult(
                verdict=Verdict.ABSTAIN,
                verifier_id="cal.kernel",
                reason="No independent verifier was supplied; execution success is not verification.",
                evidence={"output_hash": output_hash},
            )
        else:
            try:
                verification = verifier.verify(task, output)
                if not isinstance(verification, VerificationResult):
                    raise TypeError("verifier must return VerificationResult")
            except Exception as exc:  # noqa: BLE001 - verifier boundary must fail closed
                verification = VerificationResult(
                    verdict=Verdict.ABSTAIN,
                    verifier_id=getattr(verifier, "verifier_id", "unknown.verifier"),
                    reason=f"Verifier error: {type(exc).__name__}: {exc}",
                    evidence={"output_hash": output_hash},
                )
        return RunRecord(task.task_id, task.input_hash, execution, verification, output_hash)
