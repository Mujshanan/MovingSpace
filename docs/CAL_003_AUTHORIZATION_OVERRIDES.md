# CAL-003 — Version-bound authorization and human overrides

**Status:** prototype implementation on `feature/cal-003-authorization-overrides`.

## Scope

CAL-003 introduces explicit principal grants, operation/scope authorization, a version manifest, and hash-bound human override events. It does not authenticate the principal; the host is responsible for supplying a trusted identity and a correctly provisioned grant registry.

## Version binding

Every authorization and override event binds:
- contract version;
- task version;
- model version;
- software/solver version;
- CAL policy version;
- verifier version;
- task ID, operation key, and input hash.

The manifest is deterministically hashed with CAL's supported JSON encoding. That encoding is not RFC 8785 JCS.

## Authorization

Authorization is fail-closed. A request is accepted only when the principal exists in the explicit registry and both the exact operation and requested scope are granted. A denied request is still recorded as a decision event. A role label or caller-supplied principal string alone is not authentication.

## Human overrides

Override actions are `HOLD`, `REQUIRE_REVIEW`, `DISQUALIFY`, and `PERMIT_DISPATCH`. Each event binds the original evidence hash and verifier verdict, exact input hash, version-manifest hash, actor, reason, sequence, and previous event hash.

An override changes workflow disposition only. It never modifies the execution record, verification record, evidence hash, or original verdict. `PERMIT_DISPATCH` is rejected unless the original verifier verdict is `PASS`; therefore neither `FAIL` nor `ABSTAIN` can be overridden into a passing/dispatchable result.

The in-memory chain can detect accidental or deliberate modification of retained event content when checked. It is not durable, externally anchored, signed, or non-repudiable.

## Security and assurance limitations

- Principal authentication and identity proof are external responsibilities.
- The registry is in-memory configuration; no role administration, key lifecycle, expiry, revocation, or distributed policy service exists.
- Hashes provide tamper-evidence within the retained chain, not protection against an attacker who can rewrite the entire in-memory history and recompute hashes.
- No trusted clock or event timestamp is asserted.
- No production cryptographic signatures, durable ledger, external anchoring, or legal/audit-grade non-repudiation is claimed.
- CAL verification authority remains unchanged: only the independent verifier can issue `PASS` or `FAIL`; missing/invalid verification remains `ABSTAIN`.

## Acceptance criteria

- Unknown principals and ungranted operation/scope pairs fail closed.
- Authorization events bind exact task/input/version context.
- Override events form a verifiable hash-linked sequence.
- Event tampering is detected by chain verification.
- Override actions preserve original verdict and evidence identity.
- `FAIL` and `ABSTAIN` cannot be changed into dispatch permission.
- Tests and lint pass on Python 3.11 and 3.12.
