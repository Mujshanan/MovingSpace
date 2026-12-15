# CAL P0 — CRT revision-transfer guard

## Status

Implementation branch: `feat/cal-p0-crt-revision-transfer-guard`.

This is a first executable Python enforcement slice. It is not a claim that P0 is
closed: CI must pass, the Rust verifier and Lean contract must reach parity, and
deployment key management and release-path integration remain required.

## Security contract

A transferred certificate can return `PASS` only when all of the following hold:

1. The source certificate hash is internally consistent and its verdict is `PASS`.
2. The source certificate is bound to the exact source revision state hash.
3. Source, target, and certificate belong to the same project.
4. The target is the immediate child of the exact source revision.
5. Requirements identity is unchanged. A requirements change requires full re-certification.
6. The CRT decision hash is internally consistent and binds the exact certificate,
   source revision, target revision, policy, authorization event, reviewer, and debit.
7. The decision has a valid Ed25519 signature under the trusted public key registered
   for the reviewer principal.
8. The authorization event has a valid event hash and an Ed25519 signature from a
   separately trusted authorization-authority key. It is affirmative, bound to the
   exact target revision and transfer request, and scoped to
   `operation=certificate_transfer`, `action=TRANSFER`,
   `scope=certificate:transfer`.
9. The reviewer principal differs from the source certificate issuer principal, and the
   authorization authority identity differs from the reviewer identity.
10. The debit is a positive integer number of policy-defined slack units and does not
    exceed the source certificate's remaining slack.
11. The source certificate and CRT decision are single-use: the verified ledger is
    checked before append, and an atomic SQLite `BEGIN IMMEDIATE` append-once operation
    rejects any prior accepted transfer consuming either identity. This prevents
    concurrent replay and certificate double-spend.
12. The accepted transfer decision, both signatures, source/target identities, and before /
    debit / after slack values are appended to the evidence ledger. The ledger chain is
    verified and the appended event is read back before returning `PASS`.

Any failed, missing, stale, malformed, unauthorized, or untrusted condition returns
`ABSTAIN`. No exception in the ledger append/verification path can become `PASS`.

## Revision identity

A revision state hash binds:

- project and revision identifiers;
- parent revision state hash;
- requirements hash;
- physical engineering state hash;
- computational state hash.

Only one-hop transfer is supported. Multi-hop transfer must be represented as a
sequence of independently authorized and slack-debited transfers, or full
re-certification.

## Slack accounting

Slack uses non-negative integer policy-defined units, not binary floating point.
A transfer requires a strictly positive debit:

`remaining_after = remaining_before - debit`

The transfer is rejected if the debit is zero, negative, non-integral, or exceeds
available slack. The unit scale and debit policy are external policy inputs and must
be fixed by the versioned CRT policy whose hash is included in the signed decision.

## Separation of duties

The source certificate issuer cannot be the reviewer who signs its transfer decision.
The trusted mapping from reviewer principal IDs to Ed25519 public keys must be
provisioned by the host outside agent-controlled state. Principal uniqueness and
key custody are deployment responsibilities; this module does not prove that two
principal IDs represent two different natural persons.

## Adversarial tests

The test module covers:

- successful one-hop transfer and exact slack debit;
- untrusted reviewer key;
- issuer self-approval;
- reject decision, zero debit, and debit exceeding available slack;
- non-PASS source certificate;
- changed requirements;
- non-immediate child revision;
- certificate, decision, authorization-event, and signature tampering;
- ledger failure;
- cross-project transfer;
- non-integer and negative slack values.

## Explicit limitations / remaining P0 work

- The trusted Ed25519 public-key registry, key rotation, revocation, hardware custody,
  and reviewer identity proof are host/deployment responsibilities.
- Authorization events are signed by a host-controlled authorization-authority key;
  reviewer decisions are separately signed by the reviewer key. Both signatures must
  validate. Authority key custody, rotation, revocation, and policy-service isolation
  remain deployment responsibilities.
- The SQLite evidence ledger is tamper-evident, not WORM storage. A privileged actor
  able to rewrite the database and recompute its chain remains outside this module's
  protection; external anchoring is still required.
- The Rust companion is not yet wired to the MovingSpace ledger and release path.
- The module is not yet wired into every certificate issuance, reuse, or release path.
  The production release gate must consume only ledger-closed transfer outcomes.
- Lean formalization of the CRT transition/slack invariant and Rust implementation
  parity are outstanding. Python tests alone do not establish formal verification.
- No solver correctness, physical model validity, code compliance, or engineering
  safety is certified by this transfer guard.
