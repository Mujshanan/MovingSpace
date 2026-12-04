from fractions import Fraction as F
import pytest
from research.ns_vr01.benchmark import run_benchmark
from research.ns_vr01.validated import certificate


def test_end_to_end_report_passes_containment():
    report = run_benchmark(terms=35)
    assert report["status"] == "ANALYTICAL_INTERVAL_CONTAINMENT_PASS"
    assert report["arithmetic"] == "exact rational interval operations"
    assert report["quantities"]["error_bound"][0]


def test_exact_field_collapses_residual_and_error():
    result = certificate(c=F(1), terms=35)
    for key in ("J_R", "I_R", "E0", "exact_error", "error_bound"):
        assert result[key].lo == result[key].hi == 0


def test_invalid_horizon_is_rejected():
    with pytest.raises(ValueError):
        certificate(T=F(2))
