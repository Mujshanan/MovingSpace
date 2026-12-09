# CAL-018 — Reference provider adapter and durable remote policy state

## Purpose

CAL-017 defines canonical provider policy commands and signed RECEIVED/ACTIVATED receipts. CAL-018 supplies a concrete reference implementation on the provider side: file-backed SQLite state, restart-safe command idempotency, a WSGI endpoint, and a standard-library HTTP adapter.

## Provider state machine

For one provider and activation ID, the durable command record is unique:

- First receipt: validate the canonical command, provider address, current predecessor policy, and CAL-015 old/new dual-quorum transition proof.
- RECEIVED: persist the exact command and provider-signed RECEIVED receipt in a committed SQLite transaction.
- ACTIVATED: in a second transaction, update the installed policy and replace the receipt with a provider-signed ACTIVATED receipt.
- Retry: the same activation ID and command digest return the stored receipt or resume activation from RECEIVED. A changed command digest for an existing activation ID is rejected.

The policy update and ACTIVATED receipt are one SQLite transaction. A process crash after RECEIVED but before activation leaves the prior policy active; the identical command can be replayed after restart. The provider database checks the stored policy payload against its digest on startup and verifies retained command digests, receipt stages and provider signatures before returning receipts or reporting status. When the provider policy rotates over multiple epochs, recovery must supply historical provider-key pins indexed by policy digest; otherwise old receipt verification fails closed.

## HTTP interface

The reference WSGI app exposes:

- `POST /v1/providers/{provider_id}/policy/install` — receive, durably record and activate an exact command; returns the signed latest receipt.
- `GET /v1/providers/{provider_id}/policy/receipts/{activation_id}/{command_digest}` — return the latest signed receipt or 404 while no matching command is known.

The `HTTPProviderPolicyAdapter` implements CAL-017's adapter protocol using Python's `urllib`. It supports explicit request timeouts, caller-supplied headers, bounded response reads and receipt polling. HTTP/network errors are not translated into success.

## Security and deployment boundary

The WSGI app is a protocol reference, not a hardened public service. It has a bounded request body and optional authorization callback, but does not itself terminate TLS, implement an authentication system, rate-limit callers, isolate tenants, or manage private keys. Deploy behind authenticated TLS; provision and rotate provider signing keys through a separate secure key-management boundary. The adapter's `http://` support is for local tests only; production deployments must use HTTPS.

SQLite WAL and synchronous FULL provide local transactional durability subject to the filesystem and host's guarantees. The database is not WORM storage. Backups, anti-rollback controls, host hardening, database encryption, disaster recovery, provider independence and operational availability remain deployment obligations. Historical key pins must be retained independently for as long as old provider receipts are expected to remain verifiable.

## Claims and non-claims

CAL-018 demonstrates durable local provider state, idempotent retry for an exact command, recovery of a RECEIVED-but-not-ACTIVATED command, signed receipt persistence, and a concrete HTTP transport.

It does not prove provider honesty, provider independence, trusted hardware, secure key custody, protection against privileged database replacement, global atomic commit, distributed consensus, BFT, guaranteed delivery, or remote rollback. An authenticated receipt remains a provider statement. A timeout remains ambiguous until a later poll returns a verifiable receipt.

No solver correctness, physical fidelity, code compliance or engineering safety claim is made.

## Validation

CAL-018 is not validated until full pytest and Ruff pass in Deepnote against the exact final commit and GitHub Actions passes on Python 3.11 and 3.12.
