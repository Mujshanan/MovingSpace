# CAL-017 — Provider policy distribution, activation receipts and reconciliation

## Purpose

CAL-016 provides durable local policy acceptance and a threshold-acknowledged activation state. CAL-017 adds an explicit provider-facing command/receipt protocol so remote delivery evidence is not confused with local policy state.

## Command contract

Each provider receives a canonical command carrying the full new policy payload and CAL-015 dual-quorum transition proof, and bound to:
- activation ID and policy epoch;
- exact policy digest and predecessor digest;
- provider identity and the key ID pinned in that policy;
- schema and purpose identifiers.

The provider can independently validate the old/new quorum signatures against its trusted previous policy and epoch-specific provider-key pins before installation. The command digest is the idempotency key. Re-delivery of the same activation uses the same command and digest. A changed command for the same provider/activation is rejected.

## Receipt contract

A provider signs a receipt for one exact command. The only defined stages are:
- RECEIVED: the provider asserts that it received and validated the command;
- ACTIVATED: the provider asserts that the exact policy was activated locally.

Receipts bind the activation ID, epoch, policy digest, command digest, provider ID, key ID and stage. CAL verifies the provider signature against the policy's pinned key and checks the receipt against the previously recorded command. Exact duplicate receipt submission is idempotent. A conflicting receipt for the same provider/stage is rejected as equivocation.

## Durable orchestration

Outbound commands are appended to the CAL-016 hash-chained policy event history before the adapter is called. Inbound receipts are authenticated and appended to the same history. The event history survives restart and the existing CAL-016 export/verification/restore path replays the CAL-017 event types. A recovery verifier must supply epoch-specific provider key pins for the receipt's policy epoch.

The adapter contract is deliberately narrow:
- install_policy(command) must be idempotent for command_digest and activation_id;
- get_policy_receipt(command) returns a signed latest stage or None;
- network errors propagate and do not imply rejection or successful activation.

After restart, the coordinator reissues the same command and polls provider state. A missing receipt is UNKNOWN/PENDING, not proof of failure or success.

## Activation gate

The same set of providers must supply both an ACTIVATED receipt and a CAL-016 activation acknowledgement, with the intersection meeting the policy threshold. This prevents two disjoint partial quorums from being combined into a false activation claim. Both signed artifacts remain required from each counted provider. Until finalization succeeds, the prior policy remains locally active.

This dual evidence requirement is intentional: the provider receipt records remote installation state, while the CAL-016 acknowledgement is the existing policy-governance acceptance artifact.

## Operational sequence

1. Accept a policy transition and start its durable CAL-016 activation.
2. Create and persist provider commands before sending any network request.
3. Deliver commands using an idempotent provider adapter.
4. Verify and persist RECEIVED/ACTIVATED signed receipts.
5. Reconcile delayed responses by polling the same command identity after timeouts or restart.
6. Collect the independent CAL-016 activation acknowledgement quorum.
7. Finalize only when both provider ACTIVATED receipt quorum and CAL-016 acknowledgement quorum are satisfied.
8. If providers diverge or quorum is unavailable, keep the previous policy active and escalate; do not lower quorum, silently reset activation IDs, or infer remote state from timeout.

## Claims and non-claims

CAL-017 provides canonical provider commands, authenticated provider stage receipts, durable local recording, idempotent retry semantics at the adapter boundary, and quorum-gated local finalization.

It does not prove that provider software is honest, that provider storage is durable, that providers are independent, or that an unresponsive provider has or has not installed a policy. It is not distributed consensus, global atomic commit, BFT, guaranteed availability, remote rollback, or automated key custody. Provider adapters must implement durable idempotency and secure key management. Operator response to irrecoverable divergence remains an explicit governance obligation.

No solver correctness, physical fidelity, code compliance or engineering safety claim is made.

## Validation

The CAL-017 draft is not validated until full pytest and Ruff pass in Deepnote against the exact final commit and GitHub Actions passes on Python 3.11 and 3.12.
