# CAL-020 External Execution Admission Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a transport-independent CAL core that independently assesses externally executed results, requires one registered independent verifier per requested output, and records an independently verifiable decision closure in the existing EvidenceLedger.

**Architecture:** Add immutable versioned external request/result/artifact/decision contracts, a resolver and verifier registry, and an admission service that never calls an executor. Persist an ordered request/authorization/verification/decision event set through the existing EvidenceLedger and verify that closure independently.

**Tech Stack:** Python 3.11+, dataclasses, typing.Protocol, existing CAL canonical JSON/content hashing, AuthorizationService, EvidenceLedger, pytest and Ruff.

**Spec:** `docs/CAL_020_EXTERNAL_EXECUTION_ADMISSION_DESIGN.md`

## Global Constraints

- No solver or executor dispatch occurs in external admission.
- Existing `CALEngine.run()` semantics remain unchanged.
- Every requested output has exactly one registered independent verifier before PASS is possible.
- Caller identity is trusted host context; a caller-supplied principal string is not authentication.
- Every resolved artifact is re-hashed from bytes and checked against declared length.
- PASS requires affirmative authorization, exact bindings, complete artifact resolution and PASS from every required verifier.
- FAIL is reserved for a valid independent verifier FAIL; incomplete or unsupported assurance produces ABSTAIN.
- Exact duplicate submissions are idempotent; changed content under a reused request ID is rejected.
- Reuse the existing EvidenceLedger; do not create a parallel ledger.
- Python support remains >=3.11; dependencies remain unchanged unless the approved design requires otherwise.

## Review Focus

- Empty requested-output sets: reject the request rather than vacuously PASS.
- Duplicate output keys or duplicate artifact identities: reject malformed contracts before resolver/verifier calls.
- Verifier registry mutation during admission: snapshot the selected registrations at admission start and use that fixed set.
- Resolver returns a non-bytes value or a value whose byte length/hash differs: ABSTAIN, never PASS.
- Ledger append fails partway through closure: do not return a decision as durable; a later retry must detect and report the incomplete request rather than append a second conflicting closure.

---

### Task 1: External admission contracts

**Files:**
- Create: `src/cal/external_contracts.py`
- Create: `tests/test_cal_external_contracts.py`

**Interfaces:**
- Produces `ExternalArtifactReference`, `ExternalExecutionRequest`, `ExternalOutput`, `ExternalExecutionResult`, `ExternalAdmissionDecision`, and `AdmissionRejected`.
- Request includes schema version, request/execution IDs, trusted principal ID, project/graph/model IDs and revisions, operation, `VersionManifest`, input artifact references and requested output keys.
- Result binds request ID and request digest, execution ID, executor identity/version, execution status, and output descriptors.
- Artifact reference includes immutable URI/reference, SHA-256 and byte length.
- Decision includes decision ID, request ID/digest, result digest, verdict, per-output verification summaries, policy/manifest binding and evidence event references.
- All dataclasses are frozen and validate non-empty identifiers, supported schema version, lowercase SHA-256 digests, non-negative byte lengths and unique keys.
- Empty requested outputs and duplicate output keys are invalid.

- [ ] Write tests for valid canonical request/result construction and stable request/result digests.
- [ ] Write tests for invalid schema, empty output set, duplicate output keys, malformed digest, negative length and missing revision bindings.
- [ ] Run: `python -m pytest tests/test_cal_external_contracts.py -q`
- [ ] Expected: tests fail because the contracts do not yet exist.
- [ ] Implement the minimal immutable contracts and canonical digest properties using `content_hash`.
- [ ] Run the focused test command; expected: all contract tests pass.
- [ ] Commit: `feat(cal): add external admission contracts`.

### Task 2: Artifact resolver and independent verifier registry

**Files:**
- Create: `src/cal/external_verifiers.py`
- Create: `tests/test_cal_external_verifiers.py`

**Interfaces:**
- `ArtifactResolver` protocol: `resolve(reference: ExternalArtifactReference) -> bytes`.
- `ExternalOutputVerifier` protocol: `verify(request: ExternalExecutionRequest, result: ExternalExecutionResult, output: ExternalOutput, artifact_bytes: bytes) -> VerificationResult`.
- `ExternalVerifierRegistration`: output key, verifier ID, verifier version and verifier instance.
- `ExternalVerifierRegistry`: immutable snapshot method resolving exactly one registration for each requested output.
- Registration rejects blank IDs/versions, duplicate output registrations and verifier IDs equal to the claimed executor ID.
- Registry resolution returns an immutable mapping for the current admission; later registry mutation cannot change an in-flight decision.

- [ ] Write tests for exact output-to-verifier coverage, missing verifier, duplicate registration, executor/verifier identity collision and snapshot stability.
- [ ] Run: `python -m pytest tests/test_cal_external_verifiers.py -q`
- [ ] Expected: tests fail because the registry and protocols do not yet exist.
- [ ] Implement protocols, registration validation and immutable registry snapshot.
- [ ] Run the focused test command; expected: all registry tests pass.
- [ ] Commit: `feat(cal): add external verifier registry`.

### Task 3: External admission orchestration

**Files:**
- Create: `src/cal/external_admission.py`
- Create: `tests/test_cal_external_admission.py`

**Interfaces:**
- `ExternalExecutionAdmission(authorization: AuthorizationService, verifier_registry: ExternalVerifierRegistry, artifact_resolver: ArtifactResolver, ledger: EvidenceLedger)`.
- `admit(request: ExternalExecutionRequest, result: ExternalExecutionResult) -> ExternalAdmissionDecision`.
- Validate exact request/result identity and digests before resolving artifacts.
- Require the result to bind the exact request digest and execution ID. A SUCCEEDED result must include every requested output; a FAILED execution may omit outputs and produces ABSTAIN without verifier calls.
- Use `AuthorizationService` operation `external_execution.admit`, action `admit_external_execution`, and exact scope `project:<project_id>:operation:<request.operation>` so the existing grant checks bind admission to both project and underlying operation.
- Resolve and independently hash every declared input and requested output artifact; check byte lengths.
- Call exactly one selected independent verifier for each requested output.
- Aggregate verdict deterministically: any valid verifier FAIL gives FAIL; otherwise any missing/invalid/unavailable assurance gives ABSTAIN; PASS only when every requested output returns a valid PASS.
- Resolver/verifier exceptions are bounded and converted to ABSTAIN; authorization denial and identity substitution raise `AdmissionRejected`.
- This class must not import or invoke `RegistryExecutor`, `CALEngine.run()` or any solver adapter.

- [ ] Write tests using real deterministic test verifiers and a byte-backed resolver for valid PASS, valid FAIL, missing verifier, verifier ABSTAIN, verifier exception, unresolved artifact, hash mismatch, byte-length mismatch, request/result substitution, revision substitution, authorization denial, empty/extra outputs, and FAILED execution producing ABSTAIN without verifier calls.
- [ ] Add a sentinel executor/handler test proving admission never dispatches an executor.
- [ ] Run: `python -m pytest tests/test_cal_external_admission.py -q`
- [ ] Expected: tests fail because the admission service does not yet exist.
- [ ] Implement the smallest orchestration path satisfying the tests.
- [ ] Run focused tests; expected: all admission tests pass.
- [ ] Commit: `feat(cal): implement external execution admission`.

### Task 4: Evidence persistence, idempotency and closure verification

**Files:**
- Create: `src/cal/external_evidence.py`
- Create: `tests/test_cal_external_evidence.py`
- Modify: `src/cal/external_admission.py`

**Interfaces:**
- Persist ordered generic ledger events using `EvidenceLedger.append()`: `cal.external.request`, `cal.external.authorization`, one `cal.external.output.verified` per requested output, and `cal.external.decision`.
- Each event binds request ID, execution ID, request/result digests and decision ID as applicable.
- `verify_external_admission_closure(ledger: EvidenceLedger, decision_id: str) -> ExternalAdmissionClosureVerification` checks global `ledger.verify()`, exact event cardinality/order, matching IDs/digests, output coverage, verifier identity and verdict aggregation.
- Idempotency scans `ledger.replay()`: same request ID and same canonical request/result digests returns the existing decision; same request ID with changed content raises `AdmissionRejected`. An execution ID reused under a different request ID with different content is also rejected.
- An incomplete prior event sequence is detected and is never silently treated as a successful prior decision or overwritten by a retry.
- Ledger append failure is surfaced; no durable decision object is returned unless the complete closure is present and verifies.

- [ ] Write tests for event order, full closure verification, tampered/missing/duplicate/reordered/mismatched events, global ledger corruption, exact duplicate idempotency, changed-content request-ID replay rejection, execution-ID reuse rejection, incomplete prior closure and append failure.
- [ ] Run: `python -m pytest tests/test_cal_external_evidence.py -q`
- [ ] Expected: tests fail because external evidence functions do not yet exist.
- [ ] Implement append helpers, closure verifier and idempotency handling.
- [ ] Run focused tests; expected: all evidence tests pass.
- [ ] Commit: `feat(cal): persist and verify external admission evidence`.

### Task 5: Public API, documentation and regression acceptance

**Files:**
- Modify: `src/cal/__init__.py`
- Modify: `README.md`
- Create: `docs/CAL_020_EXTERNAL_EXECUTION_ADMISSION.md`
- Test: all existing CAL tests and new CAL-020 tests.

**Interfaces:**
- Export the public contracts, admission service, resolver/verifier protocols, registry, decision and closure verifier from `cal`.
- Document usage, trusted-principal boundary, resolver contract, verifier-per-output rule, PASS/FAIL/ABSTAIN aggregation, idempotency and explicit non-claims.
- Update package version to 0.20.0 only if repository release/versioning conventions on the target branch confirm CAL-020 is a versioned package increment; otherwise leave version metadata unchanged and document the decision.

- [ ] Write public-import and README contract tests if no existing test covers these.
- [ ] Run focused tests and confirm RED before implementation.
- [ ] Export the API and write usage/limitations documentation.
- [ ] Run: `python -m pytest`
- [ ] Expected: complete suite passes with zero failures.
- [ ] Run: `ruff check src/cal tests`
- [ ] Expected: zero lint errors.
- [ ] Inspect the final diff and verify that `CALEngine.run()` is unchanged.
- [ ] Commit: `docs(cal): document external execution admission` (plus a separate API export commit if needed).

## Completion gate

CAL-020 is complete only when all five tasks have recorded RED→GREEN test evidence, the complete pytest suite passes, Ruff passes, the external evidence closure independently verifies, and a final whole-branch review finds no Critical or Important defects. CAL-020 does not include a sidecar or Tessera integration; those are later milestones.
