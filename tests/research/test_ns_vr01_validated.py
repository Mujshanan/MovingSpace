from fractions import Fraction as F
from research.ns_vr01.validated import pi_bounds, exp_neg_bounds, certificate


def test_pi_interval_contains_known_decimal_bracket():
    p=pi_bounds(60)
    lower=F(3141592653589793238462643383279,10**30)
    upper=F(3141592653589793238462643383280,10**30)
    assert lower<=p.lo<=p.hi<=upper


def test_exp_negative_interval_contains_known_decimal_bracket():
    x=exp_neg_bounds(F(1),60)
    lower=F(3678794411714423215955237701614,10**31)
    upper=F(3678794411714423215955237701615,10**31)
    assert lower<=x.lo<=x.hi<=upper


def test_exact_error_is_below_enclosure_interval_lower_endpoint():
    r=certificate(terms=60)
    assert r["exact_error"].hi<=r["error_bound"].lo
    assert r["I_R"].lo>0


def test_exact_scale_has_zero_residual_and_error():
    r=certificate(c=F(1),terms=60)
    for k in ("J_R","I_R","E0","exact_error","error_bound"):
        assert r[k].lo==r[k].hi==0


def test_rejects_horizon_outside_theorem_scope():
    import pytest
    with pytest.raises(ValueError):
        certificate(T=F(3,2))


def test_rejects_insufficient_exponential_series_order():
    import pytest
    with pytest.raises(ValueError):
        certificate(terms=3)
