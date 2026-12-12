# CAL-VERDICT-001: Total, fail-closed verdict resolution

Status: specification and reference implementation added; compiler/test execution still required before acceptance.

## Scope

This specification resolves the outcomes of a finite, non-empty set of required checks. It does not perform structural analysis, determine code applicability, certify numerical evidence, or execute a GHRS state reset. Those are upstream/downstream responsibilities.

The resolver is pure and deterministic. It consumes explicit premises and already evaluated check statuses.

## Types

Each required check has exactly one status:

- `OK`: the check was evaluated and its requirement was established.
- `VIOLATED`: the check was evaluated and a requirement was demonstrably violated.
- `INDETERMINATE`: the check could not be established either way.

The gate returns one disposition:

- `ABSTAIN`: no defensible verification conclusion is available.
- `GHRS_RESET`: the reuse gate requires a reset/re-anchor transition.
- `FAIL`: at least one applicable engineering bound is violated.
- `PASS`: every required check is established as OK.

`GHRS_RESET` is a control disposition, not a structural verification verdict. A caller must execute and verify the reset/re-anchor protocol separately. It must not reinterpret this result as PASS.

## Premises

A valid evaluation requires:

1. a non-empty scope identifier;
2. an applicable scope;
3. an explicit completeness assertion for the required evidence;
4. a non-empty tuple of required check statuses.

The completeness assertion is a trusted input contract: this resolver cannot independently discover omitted checks. The component constructing the check set must bind its scope and completeness evidence to the applicable specification/version.

## Precedence

The precedence is:

`ABSTAIN > GHRS_RESET > FAIL > PASS`

Resolution order:

1. ABSTAIN if premises are missing/invalid, scope is inapplicable, evidence is incomplete, the check set is empty/invalid, or any check is indeterminate.
2. GHRS_RESET if the premises require reset/re-anchoring.
3. FAIL if any check is VIOLATED.
4. PASS only when all checks are OK.

This order intentionally makes uncertainty dominate both reset and violation. Reset dominates a bound violation because the prior reuse state must not be reused; the bound result is not accepted as the terminal disposition until the reset protocol is handled.

## Safety properties

- **Totality:** every input produces a `GateResult` (invalid runtime inputs abstain).
- **Determinism:** equal premises and check tuples produce equal results.
- **Fail-closed:** invalid, missing, empty, inapplicable or indeterminate inputs cannot PASS.
- **Precedence:** the first applicable rule in the order above determines the result.
- **PASS soundness relative to the supplied check set:** PASS implies valid premises, non-empty checks, and every check is OK.
- **No false verification from execution:** solver success is not a check status and cannot itself authorize PASS.

## Files

- `src/cal/verdict.py`: Python reference resolver.
- `tests/test_cal_verdict.py`: unit, adversarial and exhaustive small-state tests.
- `formal/MovingSpaceFormal.lean`: Lean definitions and initial precedence lemmas.

## Acceptance conditions

Before marking this specification verified:

1. run the full pytest suite;
2. run Ruff;
3. run `lake build` in `formal/`;
4. review the generated check set and completeness certificate boundary;
5. connect the result to the production Rust/Python boundary without allowing callers to forge a PASS status.

The Lean source has been authored but is not claimed compiler-checked in this change. Tests are authored but are not claimed executed in this change.
