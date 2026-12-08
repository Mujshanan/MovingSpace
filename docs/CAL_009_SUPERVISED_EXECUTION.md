# CAL-009 — Immutable execution bundles and supervised process isolation

## Objective
Move from CAL-008's in-process best-effort identity measurement to a separately
supervised child-process boundary with content-addressed input staging and an
execution receipt bound to the bundle, executable, command and captured outputs.

## Bundle construction and staging
- Bundle paths are canonical POSIX relative paths; absolute paths, traversal,
  backslashes, empty names and non-byte payloads are rejected.
- Each regular file is measured by SHA-256 and byte size. A deterministic manifest
  hash identifies the sorted path/digest/size set.
- Staging uses a temporary directory and atomic rename into a directory named by the
  bundle hash. Files are set to mode 0444 and directories to 0555.
- Existing content-addressed directories are verified rather than overwritten.
  Pre-launch and post-execution checks reject unexpected files, symlinks, changed
  bytes, manifest mismatch and writable modes.

## Supervised execution
- Commands are explicit argument vectors and are launched with shell=False in a new
  child process; stdin is closed and stdout/stderr are captured.
- The environment is reduced to a small baseline plus explicit caller overrides.
- POSIX launches use a new session and timeout handling kills the process group.
  Windows launches use a new process group and terminate the direct child on timeout.
- The receipt binds task/run identifiers, bundle hash, executable SHA-256, argv hash,
  child PID, return code, timeout/termination outcome, elapsed duration, stdout and
  stderr SHA-256 digests, and post-run bundle verification.
- With an EvidenceLedger, CAL records cal.bundle.staged, cal.process.started and
  cal.process.completed in order. A failure to persist the started event terminates
  the child before propagating the ledger error.

## Integration boundary
CAL-009 exposes an explicit low-level `SupervisedProcessRunner` API and optional
ledger events. It does not silently replace the existing `CALEngine` /
`RegistryExecutor` in-process execution path. Existing CALEngine runs retain their
current behavior; an adapter must deliberately construct a bundle and command and
consume the resulting receipt. Adapter-specific integration into the complete
CALEngine verification/RunRecord lifecycle remains a follow-on task.

## Limits and non-claims
- Read-only permission bits are not immutable storage. The staging owner or a
  privileged actor can change permissions or bytes; pre/post checks detect many but
  not all races. A process may mutate and restore content between checks.
- This is process separation, not a hardened sandbox or container. No seccomp,
  namespaces, cgroups/job objects, network isolation, resource quotas, privilege
  dropping, syscall filtering, or protection from kernel/administrator compromise
  is claimed.
- Output capture is currently memory-buffered and has no byte quota; hostile or
  unbounded child output can exhaust memory.
- The executable digest is measured before launch by filesystem path. It is not an
  OS attestation of the exact image mapped by the kernel.
- Child process identity and captured digests do not prove solver correctness,
  physical fidelity, regulatory compliance, or engineering safety.
- Ledger records remain subject to the CAL-004 SQLite threat model; they are not WORM
  or externally anchored.

## Validation
Tests cover deterministic staging, unsafe paths, staged tampering, child-process
identity, successful and nonzero exits, timeout termination, post-run mutation
detection, and ledger event binding. Deepnote and GitHub Actions results must be
reported against the exact commit under test.
