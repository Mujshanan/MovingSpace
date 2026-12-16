# Python execution and verification contract

## Purpose

MovingSpace has more than one possible execution interface, but it must have only
one maintained implementation of its mathematics and one canonical verification
procedure. An execution interface is not an independent implementation and is
not, by itself, an independent verification authority.

## Single-source rules

1. The repository source under `src/movingspace` is authoritative.
2. Both private and user-visible Python sessions must use the same checked-out
   revision when performing work intended to affect the project.
3. Do not copy mathematical algorithms into runtime-specific notebooks or helper
   files. Put reusable logic in the package and import it.
4. Keep dependencies and supported Python versions in `pyproject.toml`.
5. Keep tests in `tests/`; a runtime-specific check is not a substitute for them.
6. Record the repository commit, input data identity, and verification result
   with any research artifact that makes a numerical or certification claim.

## Canonical command

After installing the development environment:

```bash
python -m pip install -e ".[dev]"
python scripts/verify.py
```

The script runs the test suite and then Ruff using the same interpreter that
launched it. GitHub Actions invokes this same script, so local and CI procedures
cannot silently drift into different command sequences.

## Runtime responsibilities

- Private Python: exploratory calculations, debugging, independent derivations,
  and inspection. Promote reusable and validated logic into the repository.
- User-visible Python: generate reproducible reports, tables, plots, and files
  from the repository implementation. Do not maintain a second implementation.
- GitHub Actions: clean-environment regression gate on the committed revision.
- Independent mathematical checks: separate algorithms or exact/interval
  arguments where required by the claim. Re-running the same Python function in
  two sessions is not independent verification.

## Certification boundary

A passing test suite establishes only that the tested checks passed for that
revision and environment. It does not establish theorem validity, correctness of
the geometry-to-matrix assembly, enclosure of floating-point/modeling error, or
end-to-end certification. Those require explicit mathematical assumptions,
validated inputs, sound enclosures, and independent evidence.

## Reproducibility record

For each published benchmark result, retain at least:

- repository URL and full commit SHA;
- Python version and dependency lock/export or resolved package versions;
- exact input-data hashes and parameter values;
- canonical command and complete output;
- test/CI run URL where available;
- scope and limitations of what was actually verified.
