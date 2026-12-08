# CAL-010 — Attestation-Bound Supervised CALEngine Execution

CAL-010 adds an explicit opt-in supervised execution path to CALEngine. The existing
registered in-process executor remains the default.

## Admission and bundle binding

A supervised run requires a ledger, exact VersionManifest, affirmative authorization
event, and CAL-007 ArtifactAttestation. CAL verifies the attestation against the manifest,
copies only the four required artifact roles into a content-addressed bundle, and
revalidates the source attestation after staging. The bundle digest includes the
artifact-attestation hash as a binding field. The solver entrypoint must be named
explicitly and is bound by its staged SHA-256 digest.

## Launch contract

The caller supplies an explicit argument vector; CAL does not construct commands from
TaskSpec inputs or use a shell. The entrypoint role must appear explicitly in the
argument vector. The CAL-009 runner records executable digest, argv digest, PID, timeout
and exit outcome, full stdout/stderr hashes, bounded retained prefixes, and pre/post
bundle verification. Process events are bound to the CAL run/task/manifest,
authorization, artifact attestation, measured runtime and staged entrypoint.

Child stdout is decoded only as a JSON object. Non-zero exit, timeout, bundle mutation,
truncated stdout, or malformed/non-object JSON becomes a failed ExecutionResult. CAL
then emits ABSTAIN rather than treating process success as verification. An independent
Verifier is still required for PASS or FAIL.

## Evidence closure

Run closure verifies the normal CAL event sequence plus exactly one staged-bundle,
process-start and process-completion sequence for supervised runs. It checks ordering,
artifact-attestation binding, entrypoint digest, process receipt consistency, and
RunRecord bindings. Existing in-process runs do not require process events.

## Explicit limitations

- Read-only staging permissions are best-effort, not immutable storage.
- A child process is not a hardened sandbox. There are no OS resource quotas, network
  isolation, privilege dropping, namespaces or seccomp policy.
- The executable digest is measured by path; it does not prove the exact executable
  image mapped by the kernel.
- Output hashing and retained-prefix limits do not impose OS-level resource quotas.
- This does not prove solver correctness, physical fidelity, code compliance, or
  engineering safety. Human approval remains outside the kernel.
