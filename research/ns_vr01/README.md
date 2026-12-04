# NS-VR-01A — closed-form 2D Navier–Stokes enclosure

Run `python -m pytest -q tests/research` and `python -m research.ns_vr01.benchmark`.

The evaluator uses exact rational interval endpoints. π is enclosed by Machin's identity and alternating arctangent series. Negative exponentials use alternating Taylor bounds, halving, and squaring; positive exponentials use reciprocal intervals. The evaluator requires at least four Taylor terms so the exponential enclosure stays strictly positive throughout its supported interval. Decimal output is display-only; containment is checked on exact rational endpoints.

`symbolic_audit.py` uses SymPy in development tests to check divergence, boundary traces, the five spatial integral identities, and the scaled strong-residual identity. SymPy is not used by the runtime rational-interval evaluator.

Scope: this evaluates the closed-form manufactured-field expressions. It does not certify arbitrary solver outputs, general finite-element residuals, 3D regularity, or model discrepancy.
