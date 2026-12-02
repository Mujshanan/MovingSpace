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
