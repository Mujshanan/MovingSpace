# GHRS formal and executable checks

This repository contains a small formal core and an executable regression model for the Gated Horizon-Revision Structure (GHRS).

## Scope

- formal/MovingSpaceFormal/GHRS.lean formalizes the one-step transition, exact acceptance conditions, absorbing abstention, and conservative resource-order lemmas.
- Lean resource quantities are Nat. This is a discrete-resource formal instance; it is not a formalization of arbitrary real-valued resource quantities.
- tests/test_ghrs_contract.py exhaustively checks finite integer instances of the resource-order implications and tests progression, compatibility, verification, horizon, drift, and abstention behavior.
- Neither the Python tests nor the abstract Lean core establish the soundness of a concrete FEM/CFD checker. Each application still needs its own encoding, lifted-transition correspondence, and checker-soundness proof.

## Run locally

    python -m unittest discover -s tests -v
    cd formal
    lake update
    lake build

GitHub Actions runs the Python regression tests and Lean build on pushes and pull requests affecting the corresponding files.


## Finite-path capped-slack threshold

- `formal/MovingSpaceFormal/GHRS/CappedSlack.lean` formalizes the real-valued recurrence over a finite path, the pairwise horizon-cap feasibility condition, feasibility at initial slack `totalDelta`, and failure at the final step for every smaller initial slack.
- The exact threshold is `s0_min = totalDelta` when the cap-feasibility and `totalDelta ≤ H` hypotheses hold.
- The Lean theorem is separate from the existing Nat-valued executable GHRS transition model. It does not certify a concrete FEM transfer estimator or QoI enclosure.
- `benchmarks/ghrs_capped_slack.py` is the integer reference model; `tests/test_ghrs_capped_slack.py` exhaustively checks small finite paths, cap infeasibility, ordering effects, and separation of horizon and drift costs.

Run the full Python suite with `python -m unittest discover -s tests -v`. The Lean workflow builds the imported capped-slack module and rejects unfinished proof markers.


## Multi-stage workflow governance

- `formal/MovingSpaceFormal/GHRS/MultiStage.lean` formalizes the separation between canonical workflow state, declared stage progression, gate outcomes, recoverable candidate rejection, and mandatory absorbing abstention.
- Representation and formulation identity are explicit state fields. Physical load and parameter coordinates are deliberately unconstrained by the stage-progression relation, so non-monotone load paths and reversible parameter changes are not mistaken for workflow regressions.
- The gate report keeps admissibility, progression, symmetric compatibility, independent evidence acceptance, reserve slack, horizon cap, and drift budget as separate Boolean obligations. This is a protocol interface: evidence truth and adapter soundness remain application-specific obligations.
- Candidate rejection preserves the current accepted state. A mandatory failure records its step index and enters absorbing abstention. Simultaneous failure causes are retained by the executable model.
- `benchmarks/ghrs_multistage.py` and `tests/test_ghrs_multistage.py` provide the executable reference semantics and regression tests for formulation switches, non-monotone physical/configuration changes, multi-cause failure, recovery, and abstention.
- The multi-stage Lean module is imported by the library root and is included in the existing Lean 4.19 CI build.

Run:
```bash
python -m unittest discover -s tests -v
cd formal && lake build
```

The multi-stage module does not prove that a particular FEM, IGA, meshfree, XFEM, or ROM adapter supplies sound physical evidence. That remains a separate adapter-verification theorem and benchmark obligation.
