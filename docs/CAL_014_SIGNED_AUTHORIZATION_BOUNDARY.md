# CAL-014: Signed Authorization at Execution Boundaries

Status: implemented prototype; deployment hardening remains open.

## Security objective

A ledger-backed CAL execution must not dispatch an engineering adapter merely because a caller supplies an affirmative authorization object or a recomputed SHA-256 event hash. The authorization event must be signed by a separately trusted host authority.

## Verification contract

The verifier reconstructs the canonical authorization payload from the event fields:

- sequence, task ID, operation, input hash, manifest hash;
- principal ID, action, scope, and affirmative/denied disposition;
- reason, previous-event hash, and authority ID.

The event hash is SHA-256 over the canonical payload. The Ed25519 signature is checked over the ASCII event-hash bytes using the public key selected by the event's authority ID from host-trusted configuration. The signature itself is excluded from the event-hash payload.

An event is rejected if its authority is unknown, signature is absent or malformed, signature verification fails, or the canonical event hash does not match.

## Enforcement points

1. **Ledger-backed CALEngine:** verifies the authority signature before appending authorization evidence, writing the run-start event, or dispatching a registered or supervised adapter.
2. **External assurance admission:** requires an AuthorizationService configured with a signing authority; verifies each new event before persistence.
3. **External assurance recovery:** verifies the signature of every restored authorization event as well as its sequence, hash, and previous-event chain before accepting persisted state.
4. **CRT transfer:** independently verifies the authorization-authority signature and the reviewer decision signature. The authorization authority, certificate issuer, and reviewer are distinct principals.

## Trust assumptions

- Trusted public keys are provisioned by the host, not accepted from the request, LLM, MCP server, solver, or engineer-controlled payload.
- The private signing key must be held outside untrusted agents and adapters. Production deployments should use an OS key store, HSM, or isolated signing service.
- Test fixtures use deterministic keys solely for reproducibility; those keys are not deployment credentials.
- Principal identity proofing, key rotation, revocation, expiry, and policy administration are host/deployment responsibilities and are not solved by a valid Ed25519 signature alone.

## Failure behavior

Missing or invalid signatures fail closed. Ledger-backed engine dispatch raises a permission error before adapter execution. External assurance returns ABSTAIN for a new invalid authorization request and rejects recovery if persisted authorization evidence fails signature verification.

## Validation

The MovingSpace test suite covers valid signed admission, persisted-event signature revalidation after restart, and rejection of an unsigned engine authorization before dispatch with no evidence append. Python 3.11 and 3.12 tests and Ruff passed on the feature branch.

This document describes tested software behavior, not a proof of deployment security, human identity, solver correctness, or engineering safety.
