# CAL-006 — Execution identity and evidence closure

## Objective
Make every ledger-backed CAL run independently checkable against one affirmative,
version-bound authorization decision, one immutable task/input identity, one execution
attempt, one verifier result, and one terminal RunRecord.

## Run admission
A ledger-backed `CALEngine.run` now requires:
- a `VersionManifest` with a deterministic manifest hash;
- an affirmative CAL-003 `AuthorizationEvent`;
- exact equality of task ID, operation, input hash, and manifest hash between the
  authorization event and the proposed run;
- a valid authorization-event hash.

A missing, denied, malformed, or mismatched authorization is rejected before adapter
dispatch. The authorization event is appended before the run-start event. The run
identity then carries its authorization event hash as well as the manifest hash.

The no-ledger API remains compatible with the earlier CAL engine. This strict admission
contract applies to ledger-backed execution.

## Closure verification
`EvidenceLedger.verify_run_closure(run_id)` independently checks:
1. the complete ledger hash chain and retained head;
2. exactly one ordered run event sequence: start, execution outcome, verifier outcome,
   RunRecord, terminal completion;
3. exactly one matching affirmative authorization event preceding run start;
4. agreement of authorization, run-start, execution, verifier, RunRecord and terminal
   bindings for task, operation, input hash, manifest hash and authorization hash;
5. RunRecord execution status and output hash against the execution event;
6. RunRecord verifier verdict and terminal verdict against the verifier event;
7. failed execution closes only with ABSTAIN.

The result reports errors rather than repairing, inferring, or fabricating missing
evidence. A ledger may be internally hash-valid yet a particular run may fail closure.

## Override boundary
Human override remains a separate workflow-disposition event. It does not change the
original verifier verdict or the RunRecord. Hosts must persist authorization and
override events at their governance boundary. CAL-006 does not treat an override as
permission to rewrite a closed verification result.

## Limitations and non-claims
- Authorization principals and grants remain host-supplied; CAL does not authenticate
  the person or prove that a principal ID represents a real human.
- The manifest binds version identifiers; it does not prove that deployed binaries,
  policies, or solver artifacts actually correspond to those identifiers.
- Hashes are not digital signatures. No trusted timestamp, external anchor, WORM
  storage, production key lifecycle, distributed consensus, or regulatory compliance
  is provided.
- A privileged actor can still rewrite a local SQLite database and recompute its hash
  chain. Closure verification detects inconsistent retained evidence, not a fully
  rewritten database with a recomputed chain.
- Solver side effects and ledger transactions are not atomic together. Interrupted
  execution can remain incomplete and requires external reconciliation.
- A valid closure proves internal evidence consistency under the recorded identity
  contract. It does not prove solver correctness, physical fidelity, code compliance,
  or engineering safety.
