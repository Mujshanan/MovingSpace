# CAL External Assurance Sidecar Protocol v1

Status: proposed contract; implementation and security review pending.

## Boundary

Tessera and engineering adapters execute external software. CAL does not launch, supervise, retry, or control the solver in external-assurance mode. CAL admits a declared execution before dispatch and independently verifies the returned result. The sidecar owns authorization, manifest/artifact binding, verifier selection, durable admission state, verification, and evidence closure. Its service principal and grants are host-controlled configuration; the protocol does not authenticate a human engineer.

Transport v1 is NDJSON over a dedicated child-process stdin/stdout pipe. One UTF-8 JSON object per line; one response line per request. stdout is protocol-only; diagnostics go to stderr. A local socket is deferred. Enforce bounded line sizes, strict JSON, finite numbers, read/write deadlines, and deterministic shutdown. Unknown versions/operations, duplicate IDs, malformed JSON, timeouts, EOF, and internal errors fail closed.

## Envelope

    {"protocol":"cal.external-assurance/1","request_id":"uuid","operation":"admit_execution","payload":{}}

Responses echo request_id. A request ID is unique per transport session. Identical-byte retries may return the original recorded response; reuse with different bytes is a protocol violation.

## Operation: admit_execution

Payload fields:

- schema_version: 1
- execution: project_id, immutable revision_id, unique run_id, external_system, adapter_id/version, operation, input, input_hash, model_fingerprint
- cal_binding.task: task_id, operation, inputs, input_hash
- cal_binding.version_manifest: complete typed CAL VersionManifest
- cal_binding.authorization_request: action and scope only; the sidecar resolves the principal from host-controlled launch configuration and creates the CAL authorization event internally. The request must not be allowed to nominate an arbitrary principal.
- cal_binding.artifact_attestation: manifest_hash, attestation_hash, and exactly four artifact descriptors (solver, verifier, policy, configuration), each with controlled local path, SHA-256, and size_bytes
- verifier: registered verifier_id/version/SHA-256

Example:

    {
      "protocol":"cal.external-assurance/1",
      "request_id":"uuid",
      "operation":"admit_execution",
      "payload":{
        "schema_version":1,
        "execution":{"project_id":"p1","revision_id":"r7","run_id":"run-001","external_system":"openseespy","adapter_id":"tessera.openseespy","adapter_version":"0.1.0","operation":"linear_static_truss","input":{},"input_hash":"<sha256>","model_fingerprint":"<sha256>"},
        "cal_binding":{"task":{"task_id":"task-001","operation":"linear_static_truss","inputs":{},"input_hash":"<sha256>"},"version_manifest":{},"authorization_request":{"action":"execute","scope":"execute"},"artifact_attestation":{"manifest_hash":"<sha256>","attestation_hash":"<sha256>","artifacts":[{"role":"solver","path":"/trusted/solver","sha256":"<sha256>","size_bytes":1},{"role":"verifier","path":"/trusted/verifier","sha256":"<sha256>","size_bytes":1},{"role":"policy","path":"/trusted/policy","sha256":"<sha256>","size_bytes":1},{"role":"configuration","path":"/trusted/config","sha256":"<sha256>","size_bytes":1}]}},
        "verifier":{"verifier_id":"truss-reference-v1","verifier_version":"1.0.0","verifier_sha256":"<sha256>"}
      }
    }

Rules:

1. CAL recomputes canonical hashes; caller-supplied hashes are claims to verify, not trusted inputs. Tessera execution input and CAL task input must match under an explicit mapping.
2. CAL validates the complete typed manifest and all cross-bindings. The sidecar uses its host-configured service principal and grant registry to create and persist the authorization event itself. A principal string supplied by Tessera is not an authentication credential. Human identity/authentication remains outside this v1 protocol and must be provided by the host if required.
3. Artifact paths are host-local capabilities. The sidecar constrains them to configured trusted roots, rejects symlinks/non-regular files, and hashes bytes itself. The caller cannot set trusted roots.
4. Verifiers must be sidecar-registered and digest-pinned. Never import code or execute a verifier based only on a caller-supplied path or identifier.
5. Persist admission before returning ADMIT. CAL does not start the solver.

Success returns decision ADMIT, opaque admission_id, binding_hash, and durable ledger sequence/hash. Verified policy/authorization denial returns REJECT. Integrity, identity, verifier availability, or evidence uncertainty returns ABSTAIN. No missing or invalid admission may be interpreted as permission.

## Operation: verify_external_result

Payload:

    {
      "protocol":"cal.external-assurance/1",
      "request_id":"uuid",
      "operation":"verify_external_result",
      "payload":{"schema_version":1,"admission_id":"<opaque-id>","binding_hash":"<sha256>","execution_result":{"project_id":"p1","revision_id":"r7","run_id":"run-001","external_system":"openseespy","adapter_id":"tessera.openseespy","adapter_version":"0.1.0","operation":"linear_static_truss","input_hash":"<sha256>","model_fingerprint":"<sha256>","status":"SUCCEEDED","return_code":0,"output":{},"stdout_sha256":"<caller-asserted-sha256>","stderr_sha256":"<caller-asserted-sha256>"}}
    }

Rules:

- Every result must repeat the complete admitted run identity: project_id, revision_id, run_id, external_system, adapter_id, adapter_version, operation, input_hash, and model_fingerprint. CAL compares every field to the admission record before invoking the verifier; missing or mismatched fields return ABSTAIN.
- Admission is single-use and bound to project, immutable revision, run, input/model fingerprints, manifest, authorization, artifact set, external system, adapter, and verifier digest.
- Unknown, expired, consumed, or mismatched admission returns ABSTAIN and a durable failure event.
- CAL invokes only the pre-registered independent verifier. The returned verifier_id must equal the digest-pinned registered verifier identity. Never trust a caller-supplied verdict, verifier result, or evidence.
- stdout_sha256 and stderr_sha256 in protocol v1 are caller-reported metadata only. CAL does not independently verify these digests unless the corresponding log bytes are supplied as content-addressed artifacts and checked against the manifest; they must not be represented as independently verified log evidence.
- PASS requires external status SUCCEEDED and every configured numerical/engineering predicate to pass. Process success alone is not a CAL PASS.
- Persist result digest, verifier identity/digest, verdict/evidence, admission consumption, and closure before responding. Ledger failure or invalid closure means no PASS.
- A corrected or repeated solver run requires a new run ID and new admission.

Response shape:

    {"protocol":"cal.external-assurance/1","request_id":"uuid","ok":true,"decision":"PASS","admission_id":"<id>","binding_hash":"<sha256>","result_hash":"<sha256>","verdict":{"verdict":"PASS","verifier_id":"truss-reference-v1","reason":"independent verification passed","evidence":{}},"ledger":{"sequence":42,"event_hash":"<sha256>","closure_valid":true}}

FAIL/ABSTAIN responses include stable error_code, concise reason, and ledger evidence when persistence succeeded.

## Process and security requirements

- Launch sidecar with explicit executable/argv, no shell, controlled environment, bounded messages, deadlines, and deterministic shutdown.
- stdout is NDJSON only. Logs/tracebacks go to stderr; do not log secrets or full sensitive inputs.
- Parent validates protocol, request_id, decision enum, hashes, and closure. Missing/malformed response is ABSTAIN.
- v1 is local stdio only; no network listener.
- Sidecar state and ledger survive restart. Crash after admission leaves an incomplete state; never silently re-admit or infer PASS.
- Same request_id plus same request digest is idempotent. Same ID plus different bytes is rejected. Result verification is single-use.

## Acceptance tests

1. Valid admission -> Tessera executes external truss -> CAL independently verifies -> durable PASS closure.
2. Denied authorization -> REJECT; no permission to execute.
3. Bad manifest, artifact digest, task hash, model fingerprint, or revision -> ABSTAIN.
4. Nonzero solver exit, malformed output, nonfinite values, or numerical mismatch -> FAIL/ABSTAIN per verifier policy; never PASS.
5. Duplicate identical request is idempotent; changed bytes under same ID are rejected.
6. Unknown, expired, replayed, or mismatched admission -> ABSTAIN.
7. Crash between admission and verification recovers as incomplete, never PASS.
8. Ledger unavailable/corrupt or closure invalid -> no PASS.
9. Invalid framing, oversized line, invalid UTF-8/JSON, timeout, EOF, or process death -> caller ABSTAIN.
10. Assert CAL never starts the solver; Tessera owns the solver invocation.

## Non-claims

This protocol does not establish process sandboxing, host integrity, cryptographic remote attestation, WORM storage, physical model fidelity, code compliance, or engineering safety. Artifact paths are trusted-host references in v1. The CAL license decision remains pending; do not redistribute this prototype as a licensed product until resolved.