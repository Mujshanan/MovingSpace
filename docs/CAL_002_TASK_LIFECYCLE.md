# CAL-002 — Task lifecycle and controlled execution contracts

**Status:** implementation in progress on `feature/cal-001-core-execution`.

## Scope

CAL-002 adds an explicit, domain-independent lifecycle state machine and adapter capability declarations. It does not yet provide a distributed queue, durable event store, worker isolation, or process-level interruption.

## State model

`CREATED → VALIDATED → QUEUED → RUNNING → SUCCEEDED`

Failure ends in `FAILED`, unless the adapter explicitly declares idempotency and the error code is on its retryable allow-list. A retry is recorded as `FAILED → QUEUED`, then a new `RUNNING` attempt. `CANCELLED` is terminal and is available before execution starts.

## Retry safety

- `RetryPolicy.max_attempts` counts total attempts, not retries after the first attempt.
- A retry requires all of: an idempotent adapter declaration, an allow-listed error code, and remaining attempts.
- Unknown, permanent, or unlisted failures are not retried.
- Each lifecycle is bound to one operation key; failure and timeout reports from adapters for another operation are rejected.
- Adapter declarations are metadata, not proof that an adapter is actually idempotent. Integrations must substantiate these declarations and test them against their side effects.

## Timeouts and cancellation

The lifecycle records timeout only when an adapter that declares timeout support reports it. This layer does not forcibly interrupt a running Python handler. Likewise, cancellation by the lifecycle controller is limited to tasks that have not started; a running adapter must provide and acknowledge its own cooperative or process-level cancellation before a future extension can safely mark it cancelled.

## Event records

Each in-memory lifecycle event has a per-task sequence number, source/target state, attempt number, reason, and JSON-compatible details. The event sequence is not a durable or tamper-evident ledger. Persistence, signatures, trusted clocks, and cross-process ordering belong to later evidence-ledger work.

## Acceptance criteria

- Invalid state transitions are rejected.
- Events are emitted in deterministic per-task sequence order.
- Attempt counts increment only when execution starts.
- Retry requires declared idempotency, an allow-listed error code, and remaining attempts.
- Pre-dispatch cancellation is supported; running cancellation is not falsely claimed.
- Timeout is recorded only when reported by an adapter declaring timeout support.
- CAL-001 verification authority rules remain unchanged.
- Tests and lint pass on Python 3.11 and 3.12.
