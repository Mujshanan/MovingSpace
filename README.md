# MovingSpace and CAL

MovingSpace is the research software home for moving-space structural sensitivity analysis. This repository also hosts **CAL (Certified Automation Loop)** as a domain-independent execution, verification and evidence-control kernel.

## CAL status

**CAL-001 core, CAL-002 lifecycle, CAL-003 authorization/override, and CAL-004 durable evidence ledger prototypes (0.4.0), developed on dedicated feature branches.** The kernel separates task execution from independent verification. The lifecycle layer records explicit task states, attempt counts, adapter capability declarations and retry decisions.

CAL runs explicitly registered operations and requires an independent verifier before a result can receive `PASS` or `FAIL`. Successful execution without verification produces `ABSTAIN`.

### Authority and lifecycle invariants

- Registered handlers only; no dynamic code evaluation or implicit tool execution.
- Execution success is not verification.
- Missing, invalid, or failing verification yields `ABSTAIN`.
- Execution failures are not re-labelled as engineering infeasibility.
- Retry requires a declared idempotent adapter, an allow-listed retryable error code and remaining attempts.
- Timeout/cancellation support is declared by adapters; this lifecycle layer does not forcibly interrupt running Python code.
- The initial hash helper is deterministic for a supported JSON subset, but is not RFC 8785 JCS or a production signature/evidence ledger.
- This prototype has no production identity registry, authorization system, durable event store, cryptographic signer, distributed queue, worker isolation, or engineering solver.

## MovingSpace scope

MovingSpace continues to host research in moving-space structural sensitivity, parameter-dependent Galerkin spaces, geometry/support motion, sensitivity identities and verification-oriented structural mechanics. CAL is a separate package within the repository; its core must remain domain-independent.

## CAL quick start

```python
from cal import (
    AdapterCapabilities,
    RetryPolicy,
    TaskLifecycle,
    TaskState,
)

lifecycle = TaskLifecycle("demo-1", "solve")
lifecycle.validate()
lifecycle.enqueue()
lifecycle.start()

adapter = AdapterCapabilities(
    adapter_id="example.solver",
    operation="solve",
    idempotent=True,
    retryable_error_codes=frozenset({"TEMPORARY_UNAVAILABLE"}),
)
retry_scheduled = lifecycle.fail(
    "TEMPORARY_UNAVAILABLE",
    "Temporary adapter failure",
    adapter=adapter,
    retry_policy=RetryPolicy(max_attempts=2),
)
assert retry_scheduled
assert lifecycle.state is TaskState.QUEUED
```

The task lifecycle is an in-memory control model. It does not itself dispatch work, enforce wall-clock deadlines, or terminate running processes.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
ruff check src/cal tests
```

See [CAL-001 architecture](docs/CAL_001_CORE_ARCHITECTURE.md), [CAL-002 lifecycle](docs/CAL_002_TASK_LIFECYCLE.md), [CAL-003 authorization and overrides](docs/CAL_003_AUTHORIZATION_OVERRIDES.md), and [CAL-004 durable evidence ledger](docs/CAL_004_DURABLE_EVIDENCE_LEDGER.md) for contracts, acceptance criteria and explicit non-goals. Tessera is the downstream engineering workspace and user-facing orchestration platform.
