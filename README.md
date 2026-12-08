# MovingSpace and CAL

MovingSpace is the research software home for moving-space structural sensitivity analysis. This repository also hosts **CAL (Certified Automation Loop)** as a domain-independent execution, verification and evidence-control kernel.

## CAL status

**Initial kernel prototype (0.1.0), on branch `feature/cal-001-core-execution`.** It establishes the first executable task/execution/verification boundary; it is not a production certification system.

CAL runs explicitly registered operations and requires an independent verifier before a result can receive `PASS` or `FAIL`. Successful execution without verification produces `ABSTAIN`.

### Authority invariants

- Registered handlers only; no dynamic code evaluation or implicit tool execution.
- Execution success is not verification.
- Missing, invalid, or failing verification yields `ABSTAIN`.
- Execution failures are not re-labelled as engineering infeasibility.
- The initial hash helper is deterministic for a supported JSON subset, but is not RFC 8785 JCS or a production signature/evidence ledger.
- This prototype has no production identity registry, authorization system, durable event store, cryptographic signer, or engineering solver.

## MovingSpace scope

MovingSpace continues to host research in moving-space structural sensitivity, parameter-dependent Galerkin spaces, geometry/support motion, sensitivity identities and verification-oriented structural mechanics. CAL is a separate package within the repository; its core must remain domain-independent.

## CAL quick start

```python
from cal import CALEngine, RegistryExecutor, TaskSpec, VerificationResult, Verdict

class SumVerifier:
    verifier_id = "example.sum-check"
    def verify(self, task, output):
        expected = task.inputs["a"] + task.inputs["b"]
        return VerificationResult(
            verdict=Verdict.PASS if output["value"] == expected else Verdict.FAIL,
            verifier_id=self.verifier_id,
            reason="Independent arithmetic check",
            evidence={"expected": expected, "observed": output["value"]},
        )

engine = CALEngine(RegistryExecutor({"sum": lambda x: {"value": x["a"] + x["b"]}}))
record = engine.run(TaskSpec("demo-1", "sum", {"a": 2, "b": 3}), SumVerifier())
assert record.verification.verdict is Verdict.PASS
```

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
ruff check .
```

See [CAL-001 architecture](docs/CAL_001_CORE_ARCHITECTURE.md) for lifecycle, contracts, acceptance criteria and explicit non-goals. Tessera is the downstream engineering workspace and user-facing orchestration platform.
