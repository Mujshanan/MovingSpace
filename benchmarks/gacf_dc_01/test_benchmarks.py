from __future__ import annotations

import tempfile
from pathlib import Path

from run_benchmarks import (
    run_all, tc01_ci12_nominal, tc02_ci12_bad_estimator,
    tc03_ci12_inadmissible, tc04_dc02a_cascade, tc07_dc03n_loop_ok,
    tc09_dc03n_gain_fail, write_outputs,
)


def test_suite_has_nine_unique_cases():
    rows = run_all()
    assert len(rows) == 9
    assert len({r["test_case_id"] for r in rows}) == 9


def test_fixed_spd_refinement_is_certified():
    row = tc01_ci12_nominal()
    assert row["resolution"] == "CERTIFIED"
    assert row["envelope_violations"] == 0


def test_negative_control_is_counted_as_false_certification():
    row = tc02_ci12_bad_estimator()
    assert row["false_certified"] is True
    assert row["resolution"] == "FALSE_CERTIFIED"
    assert row["envelope_violations"] == 0


def test_indefinite_preconditioner_is_rejected():
    assert tc03_ci12_inadmissible()["resolution"] == "REJECTED"


def test_acyclic_invariant_box_has_no_violations():
    row = tc04_dc02a_cascade()
    assert row["resolution"] == "CERTIFIED"
    assert row["envelope_violations"] == 0


def test_cyclic_linear_small_gain_fixture_decays():
    assert tc07_dc03n_loop_ok()["resolution"] == "CONVERGED_NUMERICALLY"


def test_failed_sufficient_test_is_not_false_instability_claim():
    row = tc09_dc03n_gain_fail()
    assert row["resolution"] == "FINITE_HORIZON_GROWTH_OBSERVED"
    assert row["false_certified"] is False


def test_output_writer_creates_csv_and_json():
    with tempfile.TemporaryDirectory() as directory:
        rows = run_all()
        summary = write_outputs(rows, Path(directory))
        assert summary["case_count"] == 9
        assert (Path(directory) / "benchmark_results.csv").exists()
        assert (Path(directory) / "benchmark_summary.json").exists()
