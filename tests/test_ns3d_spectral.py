import unittest
import numpy as np
from ns3d_spectral import SpectralField3D, enstrophy_diagnostics, triad_production_by_pattern
from ns3d_spectral.astt import SpectralRepresentation3D

class SpectralFieldTests(unittest.TestCase):
    def make_field(self, n=8):
        x = 2*np.pi*np.arange(n)/n
        X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
        u = np.zeros((n,n,n,3), dtype=float)
        u[...,0] = np.sin(Y) + 0.2*np.cos(Z)
        u[...,1] = np.sin(Z) + 0.3*np.cos(X)
        u[...,2] = np.sin(X) + 0.1*np.cos(Y)
        uh = np.fft.fftn(u, axes=(0,1,2))
        k1 = np.fft.fftfreq(n)*n
        K = np.stack(np.meshgrid(k1,k1,k1,indexing="ij"), axis=-1)
        kk = np.sum(K*K, axis=-1)
        dot = np.sum(K*uh, axis=-1)
        mask = kk > 0
        uh[mask] -= K[mask]*(dot[mask]/kk[mask])[...,None]
        uh[~mask] = 0
        return SpectralField3D(uh)

    def test_reality_and_divergence(self):
        f = self.make_field()
        self.assertLess(f.reality_residual(), 1e-12)
        self.assertLess(f.divergence_residual(), 1e-12)

    def test_enstrophy_nonnegative(self):
        d = enstrophy_diagnostics(self.make_field(), 0.1)
        self.assertGreaterEqual(d.enstrophy, 0)
        self.assertGreaterEqual(d.palinstrophy, 0)
        self.assertTrue(np.isfinite(d.stretching_production))

    def test_triad_partition_matches_physical_production(self):
        f = self.make_field()
        pathways = triad_production_by_pattern(f, cutoff=1.5)
        self.assertEqual(len(pathways), 8)
        self.assertAlmostEqual(sum(pathways.values()),
                               enstrophy_diagnostics(f, 0.1).stretching_production,
                               places=10)

    def test_astt_transition_is_not_an_admissibility_claim(self):
        a = SpectralRepresentation3D(8, 3, 1.5, 0.1)
        b = SpectralRepresentation3D(12, 5, 2.0, 0.1)
        result = a.transition_to(b)
        self.assertTrue(result["requires_revalidation"])
        self.assertEqual(result["admissibility"], "NOT_ASSESSED")

if __name__ == "__main__":
    unittest.main()
