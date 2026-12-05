import unittest
import numpy as np

from benchmarks.spring_cube_woodbury import SpringCubeWoodburyAdapter


class SpringCubeWoodburyTests(unittest.TestCase):
    def setUp(self):
        self.adapter = SpringCubeWoodburyAdapter(
            reference_kappa=1.0, interval_radius=0.1
        )

    def test_original_benchmark_assembly(self):
        self.assertEqual(len(self.adapter.members), 28)
        self.assertEqual(len(self.adapter.vertical_members), 4)
        self.assertEqual(len(self.adapter.free_dofs), 12)
        self.assertLess(self.adapter.rank_update_assembly_error, 1e-12)
        self.assertGreater(self.adapter.mu_c, 0)

    def test_woodbury_matches_direct_full_solve(self):
        samples = self.adapter.sample_interval((0.90, 0.95, 1.0, 1.05, 1.10))
        self.assertLess(max(s.state_update_error for s in samples), 1e-10)
        self.assertLess(max(s.scalar_formula_error for s in samples), 1e-10)

    def test_local_compliance_enclosure_conditions_and_samples(self):
        candidate = self.adapter.local_enclosure_candidate()
        self.assertTrue(candidate.conditions_pass)
        self.assertIsNotNone(candidate.lower)
        self.assertIsNotNone(candidate.upper)
        samples = self.adapter.sample_interval((0.90, 0.95, 1.0, 1.05, 1.10))
        self.assertTrue(all(s.point_bound_contains for s in samples))
        self.assertTrue(all(candidate.lower <= s.direct_compliance <= candidate.upper
                            for s in samples))

    def test_nonlocal_region_is_not_silently_certified(self):
        wide = SpringCubeWoodburyAdapter(
            reference_kappa=1.0, interval_radius=2.0
        ).local_enclosure_candidate()
        self.assertFalse(wide.conditions_pass)
        self.assertIsNone(wide.radius)
        self.assertEqual(wide.status, "numerical_candidate_only")

    def test_reference_adjoint_matches_state_projection(self):
        self.assertLess(np.linalg.norm(self.adapter.p - self.adapter.z), 1e-12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
