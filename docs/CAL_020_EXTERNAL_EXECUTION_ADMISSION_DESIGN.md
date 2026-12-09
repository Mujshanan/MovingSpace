# CAL-020 — External Execution Admission Design

**Status:** Approved design; implementation plan pending review  
**Baseline:** CAL-019 commit `87e64cb7e8f894528a3edb905e3d922a93c4bec6`  
**Target branch:** `feature/cal-020-external-execution-admission`

## 1. Intent

Add a transport-independent CAL capability for independently assessing executions already performed by Tessera or another external system. CAL receives a versioned execution request and its submitted result, validates their bindings and evidence, runs registered independent verifiers for every requested output, records the assessment in the existing EvidenceLedger, and returns a traceable decision.

The key authority boundary is:

- Tessera or another external executor performs engineering computation.
- CAL does not dispatch, repeat, repair or modify that computation in this external-admission path.
- CAL independently evaluates the submitted execution and evidence.
- Engineers retain professional judgment and approval authority.

## 2. Existing implementation to reuse

The CAL-019 baseline already provides:

- `contracts.py`: canonical JSON encoding, content hashing, `Verdict`, `VerificationResult`, `TaskSpec` and `RunRecord`.
- `governance.py`: `VersionManifest`, `AuthorizationGrant`, `AuthorizationService` and hash-bound authorization events.
- `attestation.py`: content-addressed artifact attestation against an exact version manifest.
- `engine.py`: the independent `Verifier` protocol and the existing execution-plus-verification workflow.
- `ledger.py`: transactional append-only events, hash-chain verification, replay and existing run-closure checks.

CAL-020 must not modify the semantics of `CALEngine.run()` or reuse it to process external submissions, because that method dispatches registered executors.

## 3. Scope and goals

1. Define a versioned, canonical external request/result/decision contract.
2. Bind the request to project, graph, model, execution and manifest revisions.
3. Bind all declared inputs and submitted outputs to content-addressed artifacts.
4. Resolve artifact references through an explicit resolver and independently recompute SHA-256 from retrieved bytes.
5. Require exactly one explicitly registered independent verifier for each requested output.
6. Apply fail-closed authorization using CAL's existing grant model.
7. Produce deterministic PASS / FAIL / ABSTAIN verification semantics.
8. Persist request identity, authorization, verifier outcomes, artifact references and final decision in the existing EvidenceLedger.
9. Provide independent external-admission evidence-closure verification.
10. Make repeated identical submissions idempotent and detect request-ID substitution/replay.

## 4. Non-goals

- No solver execution or re-execution.
- No supervised sidecar, HTTP server, RPC transport or Tessera integration in CAL-020.
- No new parallel evidence database or ledger.
- No claim that artifact integrity proves engineering correctness.
- No automatic physical-validity, code-compliance or safety certification.
- No transport authentication in this transport-independent core. A future sidecar must authenticate the caller and pass a trusted principal context; a caller-supplied principal string alone is not authentication.
- No change to existing `CALEngine.run()` behavior.

## 5. Contract and decision semantics

The external request must include a protocol/schema version, globally unique request ID, execution ID, authenticated-principal context supplied by a trusted host boundary, project ID, graph ID and exact graph revision, model ID and exact model revision, exact CAL policy/version-manifest binding, declared input artifact references, and the requested output keys.

The submitted result must bind to the exact request ID and request digest, execution ID, executor identity/version, execution status, completion metadata, and one content-addressed artifact reference for every requested output. It may include additional unrequested outputs, but those outputs are not covered by a PASS decision unless explicitly requested and verified.

Artifact references carry an immutable reference, expected SHA-256, media type and byte length. An injected resolver retrieves bytes. CAL recomputes the digest and length; an unresolved artifact or mismatch prevents PASS. CAL stores references and digests in the ledger, not arbitrary artifact bytes.

The verifier registry maps each requested output key to exactly one verifier registration, including verifier ID and version. Each verifier receives the request, submitted result, output descriptor and resolved bytes through a narrow protocol. Verifier identity must be distinct from the claimed executor identity; this is a minimum logical separation check, not proof of organizational independence or a hardware root of trust.

Decision aggregation is deterministic:
- PASS only if every requested output has exactly one registered verifier, every required artifact resolves and matches its digest/length, authorization is affirmative, all request/result bindings match, and every verifier returns a valid PASS.
- FAIL if a valid independent verifier returns FAIL for an output.
- ABSTAIN if a verifier is missing, errors, returns ABSTAIN or malformed evidence; an artifact cannot be resolved; a required assurance condition cannot be established; or a supported verification method is unavailable.
- Authorization denial or malformed/substituted request identity is an admission rejection, not a fabricated engineering FAIL. The rejection is recorded where sufficient trusted request identity exists; otherwise the call fails closed without creating a misleading assurance decision.

A successful execution status, a producer-supplied PASS, an artifact hash, or an executor signature is never sufficient by itself to produce CAL PASS.

## 6. Authorization and identity boundary

The core uses the existing AuthorizationService with operation `external_execution.admit`, action `admit_external_execution`, and exact scope `project:<project_id>:operation:<request.operation>`. This uses the existing service's actual grant checks (operation and scope) to authorize the admission action for the specific project and underlying operation. It records the resulting authorization event in the ledger and binds it to the request digest.

The core does not authenticate a network caller. In-process callers must supply a principal context from a trusted host boundary. The future sidecar must authenticate callers (for example, mutually authenticated transport or an equivalent deployment control), map the authenticated identity to a CAL principal, and never trust a principal ID asserted only inside untrusted JSON.

## 7. Replay and idempotency

The request ID is an idempotency key:
- Repeating the exact same canonical request/result digest returns the original decision and decision ID without appending a second assurance closure.
- Reusing a request ID with a different request or result digest is rejected and must not overwrite the original decision.
- Execution IDs are bound to the request and project context. The same execution ID cannot be silently rebound to different request content, even under a different request ID.
- Ledger replay is used to detect prior request/decision events; the existing ledger chain remains the authoritative event order.

## 8. Evidence and closure

Use the existing EvidenceLedger. The external admission closure records, at minimum:

- Canonical request and result digests and their revision bindings.
- Request ID and execution ID.
- Authorization event and policy/version binding.
- Input and output artifact references, byte lengths and SHA-256 digests.
- Verifier IDs, versions, per-output verdicts, reasons and structured evidence.
- Aggregated decision and decision ID.
- Protocol/schema version and event sequence references.

Add an external-closure verifier that checks the global ledger hash chain and the complete, ordered, internally consistent event set for one decision. It must detect missing, duplicated, reordered, substituted or mismatched events. A valid local hash chain is tamper-evidence, not WORM storage or proof against a privileged actor able to rewrite the database and recompute the chain.

## 9. Failure behavior

All validation and verification boundaries fail closed. Unexpected verifier exceptions become ABSTAIN with bounded, structured error information; they do not crash into PASS. Resolver errors and digest mismatches prevent PASS. Invalid authorization is rejected. Duplicate IDs with changed content are rejected. Ledger write failures are surfaced and no successful decision is returned unless the complete decision closure is durably appended.

## 10. Acceptance criteria

- Valid externally executed submissions can be independently assessed without invoking an executor or solver.
- Every requested output requires exactly one registered independent verifier.
- Missing, duplicate or executor-identical verifier registrations cannot produce PASS.
- Request/result, project, graph, model, manifest and execution binding substitutions are detected.
- Input and output artifact bytes are independently hashed after resolution.
- Missing artifacts, mismatched hashes/lengths and unsupported verification produce ABSTAIN or rejection, never PASS.
- A valid verifier FAIL produces FAIL; all valid PASS results are required for PASS.
- Authorization denial is fail-closed and auditable where request identity is trusted.
- Exact duplicate submission is idempotent; changed content under a reused request ID is rejected.
- External evidence closure is independently verifiable using the existing ledger.
- Existing CAL execution, verifier and ledger behavior remains regression-clean.

## 11. Future integration

CAL-020 provides the pure core. CAL-021 may wrap it in a supervised process with a versioned JSON protocol. Tessera will later send completed execution packages to that sidecar and retain CAL's decision ID and independently verifiable evidence-closure reference. The sidecar must not alter the semantics of this core.
