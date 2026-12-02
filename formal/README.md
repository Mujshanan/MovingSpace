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
