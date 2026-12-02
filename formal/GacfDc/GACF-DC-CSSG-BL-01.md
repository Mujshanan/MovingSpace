# GACF-DC + CSSG Formalization Baseline

**Baseline:** GACF-DC-CSSG-BL-01  
**Branch:** `gacf-dc03n-conv-limsup`  
**Pull request:** [#6](https://github.com/Mujshanan/MovingSpace/pull/6)

## Governing architecture invariant

The Oracle proposes; the Gate filters; the Verifier alone certifies; the
Fallback is invoked on every non-certified route. Heuristic scores and
thresholds are never proof hypotheses and never influence verifier validity.

## Mathematical acceptance checklist

- [x] Specify the exact 1D residual identity for K > 0 and K u* = f.
- [x] State that the 1D radius |r|/K requires no eta < 1.
- [x] Specify the operator contraction certificate with a compatible induced
      operator/vector norm and eta < 1.
- [x] State abstention when the strict contraction bound is unavailable.
- [ ] Independently review all assumptions and theorem statements.
- [x] Add concrete scalar and one-dimensional operator regression examples.\n- [ ] Add any required finite-dimensional matrix specialization beyond the one-dimensional case.

## Lean implementation checklist

- [x] Preserve the existing heuristic/certification boundary module.
- [x] Add exact scalar residual/error identity and scalar enclosure theorem.
- [x] Add operator-norm contraction error theorem for bounded linear maps on
      one real normed space.
- [x] Keep scalar and operator theorem hypotheses distinct.
- [x] Compile the new modules on the current branch (commit `035efbe`).
- [x] Resolve compiler issues without `sorry`, `admit`, or unapproved axioms.
- [x] Confirm the full project build and unfinished-proof CI checks pass.
- [x] Add concrete regression examples for scalar and operator certificates in `GacfDc/CSSGExamples.lean`.\n- [ ] Verify the regression module through CI on the current branch head.

## Architecture checklist

- [x] Oracle is modeled as untrusted; no soundness premise is assigned to it.
- [x] Gate rejection is represented as FILTERED, not mathematical failure.
- [x] Gate admission alone cannot produce CERTIFIED.
- [x] Verifier evidence is represented by proof-bearing obligations.
- [x] Prove that either Gate label can coexist with sound and unsound
      candidate/error-bound examples; make no statistical-performance claim.
- [x] Route both FILTERED and NOT_CERTIFIED outcomes to the Fallback.
- [ ] State and prove fallback success only under explicit fallback-solver
      assumptions; routing alone is not a solver correctness theorem.

## Verification record

| Commit | Build | Unfinished-proof check | Interpretation |
|---|---|---|---|
| `d49cdbc88b8cb804a2ef8a1862ecb1735330353e` | PASS | PASS | Pre-extension baseline only |
| `035efbeabe2929539ee70c3c87e3da38b59f0314` | PASS | PASS | Run 46841779788; CSSG + boundary modules compiled |\n| `555cc780d423d400a9773cbe12ba71f902a6d1a7` | PASS | PASS | Run 46842868297; root imports include DC-03N and compactness modules |\n| `9a3a5b9c28aa80b1213f2ca003e543ec0e5e05b7` | IN PROGRESS | PENDING | Run 46843389902; regression module added; subsequent root import commit still requires verification |

A successful run on an earlier commit does not verify later changes. The
operator theorem is limited to bounded linear maps on one real normed space;
it is not a theorem for arbitrary unbounded operators or mismatched spaces.
