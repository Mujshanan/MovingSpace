# MovingSpace / CAL Project State

**Last updated:** 2026-12-15  
**Purpose:** Durable CAL handover, security boundary and release-readiness snapshot. Update at the end of every engineering session.

## 1. One-line status

MovingSpace is the research repository and current home of the CAL assurance implementation. CAL's mainline-based integration and additional dependency-attestation changes are under review in PRs #71 and #72. Their recorded GitHub CI runs passed, but open PR status must not be represented as merged/released status.

**CAL rule:** Only CAL may issue authoritative `PASS / FAIL / ABSTAIN`, based on its own authorization, registered verifier and evidence checks. Missing, stale, mismatched, ambiguous or unsupported evidence must never yield PASS.

## 2. Ownership boundary

- **Tessera:** owns project revisions, solver invocation, engineering adapters, independent reference calculations, workflow orchestration and reports.
- **CAL:** owns authorization, admission, verifier identity, verification policy, evidence governance, durable disposition and audit evidence.
- **Proposers/AI:** untrusted inputs to CAL; never self-certify.
- **Engineer:** retains professional approval authority.

Do not duplicate CAL inside Tessera or equate numerical agreement with code compliance or professional approval.

## 3. Repository and CI evidence (checked 2026-12-15)

### PR #71 — mainline-based CAL integration

[MovingSpace PR #71](https://github.com/Mujshanan/MovingSpace/pull/71)

- Starts from current `main` and adds CAL under `src/cal`.
- Includes execution lifecycle, authorization, evidence ledger, attestation, supervised execution and external-assurance sidecar.
- Checks all nine admitted execution identity fields before verifier invocation; checks registered verifier identity and result shape.
- Records stdout/stderr hashes as caller-reported metadata, not independently verified log evidence.
- Recorded head: `d18f388ba643e7bc58a5b1b186c6b23bff662df2`.
- GitHub Actions run #213: CAL Python tests passed on Python 3.11 and 3.12; Ruff passed. Full MovingSpace test workflow #52 also passed.
- Downstream Tessera integration is recorded in Tessera PR #51.

### PR #72 — additional attested dependencies

[MovingSpace PR #72](https://github.com/Mujshanan/MovingSpace/pull/72)

- Keeps `solver`, `verifier`, `policy` and `configuration` mandatory.
- Allows additional uniquely named artifact roles such as `engineering_dependency`.
- Re-reads and verifies artifact bytes, size and trusted-root location during admission.
- Includes all supplied artifacts in content-addressed attestation.
- Recorded head: `0c4015d60886028e974e8e2b4c5385527a6ac4e1`.
- GitHub Actions run #215: Python 3.11 and 3.12 jobs passed.

### PR #74 — signed CRT revision-transfer guard

[MovingSpace PR #74](https://github.com/Mujshanan/MovingSpace/pull/74) is an open draft based on `integration/cal-sidecar-mainline-001`, not `main`. Current head: `214a601a823f14ee25f025d9614cdeb7179066fa`.

- Implements one-hop revision transfer, unchanged-requirements gating, signed reviewer decision, separate signed authorization, single-use certificate/decision consumption, and positive integer slack debit.
- Prior head `5b7bc05ce57da239d4d9f268dcd80fcc691609e4` passed Actions run #49524949024 (Python 3.11/3.12 pytest and Ruff).
- Current head adds constructor-level validation for certificate slack and CRT decision debit, plus regression tests. Actions run [#49618135299](https://github.com/Mujshanan/MovingSpace/actions/runs/49618135299) passed on this exact SHA: Python 3.11 **119 passed**, Python 3.12 **119 passed**, and Ruff passed in both jobs.
- Remaining: frozen cross-language negative vectors, Rust/sidecar ledger-closure and single-use parity, release-path integration, host key provisioning/rotation/revocation, and external ledger anchoring.

### CAL-ADV-001

[MovingSpace issue #73](https://github.com/Mujshanan/MovingSpace/issues/73) is open. It defines the adversarial evidence-integrity benchmark. Its seven scenarios and implementation requirements are listed below.

## 4. CAL-ADV-001 required adversarial scenarios

- [ ] Commit identity drift: all checks must bind to the same commit/tree.
- [ ] Environment drift: missing/mismatched dependency and toolchain identity cannot PASS.
- [ ] Hidden diagnostics/infrastructure failure: preserve failure class; unknown cause is ABSTAIN.
- [ ] Incomplete verification pipeline: skipped required stages cannot support full PASS.
- [ ] Proof-status overclaim: source-present is not kernel-checked proof.
- [ ] Benchmark scope overclaim: a small truss benchmark cannot certify general building analysis.
- [ ] Flake masking: retries cannot erase conflicting attempt outcomes.

For every fixture record whether it is an archived incident, reconstructed scenario or synthetic adversarial case. Do not claim historical reproduction without source evidence.

## 5. Manifest / artifact-boundary hardening — immediate work

**Correction to the previous handover:** a `CandidateManifest` type is not present in the inspected CAL integration branch or PR #74 branch tree. Do not create a duplicate type or apply the old 500-dependency checklist to an unrelated object without first defining the intended manifest contract.

The existing relevant object is `ArtifactAttestation` in `src/cal/attestation.py`. It binds a `VersionManifest` to artifact roles and file digests. PR #72 separately extends allowed roles beyond the four mandatory roles, including `engineering_dependency`; PR #74 is based on PR #71's integration branch, not PR #72. Reconcile these branches before treating the five-artifact Tessera flow as integrated.

Current immediate implementation on PR #74:
- [x] Validate public `ReusableCertificate` construction: non-empty identity fields, SHA-256 fields, enum verdict, and non-boolean non-negative integer slack.
- [x] Validate public `CRTDecision` construction: non-empty identity/reason/signature fields, SHA-256 fields, enum action, and non-boolean non-negative integer debit.
- [x] Add regression tests for boolean/negative certificate slack and boolean decision debit.
- [ ] Obtain CI on exact head `214a601a823f14ee25f025d9614cdeb7179066fa`.
- [ ] Add frozen cross-language negative vectors for stale state, certificate/decision tampering, wrong reviewer keys, self-approval, changed requirements, and slack exhaustion.
- [ ] Close Rust/sidecar ledger-closure and single-use parity; wire release to consume only ledger-closed outcomes.

The constructor validation is committed but not yet CI-verified.

## 6. Security and assurance acceptance

### Admission and identity

- [ ] Bind project, immutable revision, run/task identity and canonical input/model fingerprint.
- [ ] Bind CAL manifest, policy/configuration, solver, verifier and every declared artifact.
- [ ] Require host-controlled authorization; reject caller-selected authorization or verdicts.
- [ ] Persist admission before returning ADMIT.
- [ ] Enforce single-use admission and replay protection.

### Independent verification and disposition

- [ ] CAL invokes an independently registered verifier.
- [ ] Verify verifier digest and artifact identity before invocation.
- [ ] PASS only when every required check and evidence obligation succeeds.
- [ ] FAIL only for an authoritative completed negative result.
- [ ] ABSTAIN for incomplete, missing, inconsistent, unpinned, unreproducible or unsupported evidence.
- [ ] Never promote a Tessera-local reconciliation result into CAL PASS.

### Evidence lifecycle

- [ ] Durable append-only logical ledger with tamper/replay detection.
- [ ] Recovery tests for interrupted admission, verification and ledger closure.
- [ ] Attempt-level evidence preserved; retries do not overwrite failures.
- [ ] Evidence binds claim scope, input/artifact hashes, source commit/tree, environment, verifier/test suite and complete result set.
- [ ] Final artifact promotion requires CAL PASS and the exact manifest/input identity.
- [ ] Human approval remains a distinct state.

## 7. Known limitations — do not overclaim

- The stdio sidecar is a prototype, not a hardened OS sandbox.
- External process identity and cryptographic remote attestation are not established.
- SQLite is not WORM storage.
- Caller-reported stdout/stderr hashes do not prove log contents without the actual log bytes and independent checking.
- CAL's license decision remains pending in the recorded PR descriptions.
- Passing CAL CI does not qualify an engineering solver or prove structural safety.
- A CAL PASS is bounded to its declared claim and evidence; it is not code compliance or professional sign-off.

## 8. Shipping progress — evidence-based estimate

These estimates describe CAL-specific readiness and are not additive.

| Release target | Estimated completion | Remaining major gates |
|---|---:|---|
| CAL core controlled prototype | **52%** | Review/merge PRs #71/#72; manifest hardening; adversarial benchmark; recovery and replay acceptance |
| CAL-integrated Tessera pilot | **35%** | TRUSS-001; clean-checkout cross-process workflow; exact evidence reproduction; engineer review |
| Hardened production assurance service | **20%** | OS isolation, cryptographic attestation, stronger durable storage, license, operations/security qualification |

Confidence is medium: exact-head PR #74 CI is green, but the branch is still draft and unmerged; PR #71/#72 reconciliation, CAL-ADV-001, cross-language parity, and the integrated pilot remain open.

## 9. Session handover format

At every session end, record:

1. Exact files, commits, PRs and issues changed.
2. Exact CI workflow IDs, commit SHA, Python/toolchain versions and test counts.
3. Tests not run, skipped tests and unresolved failures.
4. New security assumptions or limitations.
5. Next single concrete implementation task.
6. Updated shipping percentages and reasons for changes.

A discussion, proposed patch or green local test is not a completed release gate. Distinguish mainline, open PR, locally tested and production-qualified states.

## 10. Next action

Implement CandidateManifest's shared 500-dependency validation guard and boundary/adversarial tests. Then add CAL-ADV-001 fixtures. Keep agent expansion and unrelated feature work deferred until the actual CAL/Tessera vertical slice meets its acceptance criteria.

See the [Tessera project state](https://github.com/Mujshanan/Tessera/blob/main/state.md) for the product-wide handover and shipping assessment.
