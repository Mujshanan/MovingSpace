import unittest
import math
import movingspace as ms


class PublicApiTests(unittest.TestCase):
    def test_public_spring_cube_api_matches_reference(self):
        model = ms.SpringCube()
        direct = model.solve(1.05)
        woodbury = model.solve_woodbury(1.05)
        self.assertTrue(math.isclose(direct["compliance"], woodbury["compliance"], rel_tol=0, abs_tol=1e-10))
        self.assertLess(woodbury["state_update_error"], 1e-10)

    def test_float_candidate_is_never_mislabeled_as_rigorous(self):
        candidate = ms.certify_compliance_sensitivity(ms.SpringCube())
        self.assertFalse(candidate.rigorous)
        self.assertEqual(candidate.evidence_level, "floating_point_diagnostic")
        self.assertEqual(candidate.status, ms.VerificationStatus.NUMERICAL_CANDIDATE_ONLY)
        self.assertIsNotNone(candidate.lower)
        self.assertIsNotNone(candidate.upper)


if __name__ == "__main__":
    unittest.main()
