# CAL-008 — Measured execution and runtime identity

## Objective
Extend CAL-007 artifact-file attestation with a measured identity of the process,
executor implementation, selected operation handler and verifier implementation
that CAL is about to invoke.

## Runtime measurement
For a ledger-backed run, CAL captures:
- SHA-256 of the active Python executable bytes;
- Python implementation, version and cache tag;
- operating-system, release and machine facts;
- process ID;
- executor implementation source-file digest;
- selected operation handler source-file digest and, where available, marshalled
  Python code-object digest;
- verifier implementation source-file digest and code-object digest when a verifier
  is supplied.

The runtime bundle hash binds these measurements to the CAL-007 artifact-attestation
hash. Local source/executable paths are retained only in memory for remeasurement and
are not written to the evidence ledger.

## Dispatch protocol
1. CAL-007 artifact attestation and affirmative authorization are validated.
2. CAL captures runtime identity before writing admission evidence. An unmeasurable
   runtime target is rejected before dispatch.
3. CAL persists `cal.runtime.measured` before `cal.run.started`.
4. The runtime bundle hash and role-to-file digest map are included in the run binding
   and final RunRecord.
5. Immediately before adapter dispatch, CAL remeasures the Python executable,
   executor, selected handler and verifier.
6. Any mismatch records `cal.run.aborted`; adapter dispatch is not attempted.
7. Run-closure verification requires exactly one matching runtime-measurement event
   preceding run start and verifies its content hash, artifact binding, and file-hash
   map against the run and RunRecord.

## Scope and explicit limitations
- This is best-effort in-process measurement. It is not a hardware root of trust,
  operating-system measured boot, TPM quote, remote attestation, container image
  measurement, or proof of the bytes actually mapped into memory.
- Python runtime facts and file/code-object digests improve identity evidence but do
  not detect every form of monkey-patching, native extension substitution, dynamic
  library replacement, JIT/runtime mutation, or kernel compromise.
- The Python executable is hashed from its path; CAL does not prove that the running
  process was launched from those exact bytes.
- Remeasurement immediately before dispatch narrows but does not eliminate the
  time-of-check/time-of-use interval.
- No immutable bundle staging, namespace isolation, sandbox, filesystem locking,
  process supervision, signing, trusted timestamp, external anchor, or WORM store is
  provided.
- Runtime identity consistency is not proof of solver correctness, physical fidelity,
  code compliance, or engineering safety.
- Principal authentication and grant administration remain host responsibilities.

## Intended next hardening
A production-grade execution boundary should stage a content-addressed bundle into
an immutable/read-only location, launch it in an isolated supervised process or
container, capture OS/hardware-backed measurements where available, and bind the
supervisor's observed process/image identity into CAL evidence. Those controls must
be separately implemented and validated; CAL-008 does not claim them.
