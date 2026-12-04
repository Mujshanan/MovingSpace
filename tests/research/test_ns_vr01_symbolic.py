from research.ns_vr01.symbolic_audit import run_symbolic_audit


def test_manufactured_field_and_integral_identities_symbolically():
    result=run_symbolic_audit()
    assert result["divergence"]==0
    assert all(v==0 for v in result["boundary_values"])
    assert all(v==0 for v in result["identity_differences"].values())
    assert all(v==0 for v in result["residual_scaling_differences"])
