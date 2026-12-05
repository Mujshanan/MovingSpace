import movingspace as ms


def test_public_spring_cube_api_matches_reference():
    model = ms.SpringCube()
    direct = model.solve(1.05)
    woodbury = model.solve_woodbury(1.05)
    assert direct["compliance"] == pytest_approx(woodbury["compliance"], 1e-10)
    assert woodbury["state_update_error"] < 1e-10


def test_api_never_mislabels_float_candidate_as_rigorous():
    model = ms.SpringCube()
    candidate = ms.certify_compliance_sensitivity(model)
    assert candidate.rigorous is False
    assert candidate.evidence_level == "floating_point_diagnostic"
    assert candidate.status == ms.VerificationStatus.NUMERICAL_CANDIDATE_ONLY
    assert candidate.lower is not None and candidate.upper is not None


def pytest_approx(value, tolerance):
    # Avoid an extra test dependency in the library's runtime API.
    return _Approx(value, tolerance)


class _Approx:
    def __init__(self, value, tolerance):
        self.value, self.tolerance = value, tolerance

    def __eq__(self, other):
        return abs(float(other) - float(self.value)) <= self.tolerance
