# NS-VR-01A — closed-form 2D Navier–Stokes enclosure

This isolated research artifact evaluates the closed-form residual-to-error bound for the manufactured smooth 2D field in `NS-VR-01A.md`.

## Run

```bash
python -m pytest -q tests/research
python -m research.ns_vr01.benchmark
```

## Arithmetic design

`validated.py` uses rational endpoints (`fractions.Fraction`) throughout. It encloses π using Machin's identity and alternating arctangent series. It encloses negative exponentials using alternating Taylor bounds on [0,2], with argument halving and squaring for [0,4]. Positive exponentials are enclosed by reciprocal intervals. All subsequent formula evaluations use interval operations with rational endpoints.

The arithmetic avoids binary floating-point rounding in the certificate evaluation. Decimal output is presentation only; the containment assertion is performed on exact rational endpoints.

## Scope

The program validates evaluation of the closed-form manufactured-field expressions. It does not independently prove the PDE theorem, certify an arbitrary solver output, validate a general finite-element residual, or bound model discrepancy. The analytical theorem and its hypotheses remain the authority; the code checks the benchmark arithmetic and exact-error containment.
