"""Physical-space enstrophy and vortex-stretching diagnostics."""
from dataclasses import dataclass
import numpy as np
from .field import SpectralField3D

@dataclass(frozen=True)
class EnstrophyDiagnostics:
    enstrophy: float
    palinstrophy: float
    stretching_production: float
    viscous_enstrophy_rate: float
    enstrophy_rate_rhs: float

def enstrophy_diagnostics(field: SpectralField3D, viscosity: float):
    """Evaluate E1, D2, <omega.S.omega>, and P - nu*D2 for one snapshot."""
    if not np.isfinite(viscosity) or viscosity <= 0:
        raise ValueError("viscosity must be finite and strictly positive")
    omega, strain = field.vorticity(), field.strain()
    grad_sq = 0.0
    for axis in range(3):
        derivative_hat = 1j * field.wavevector_grid[..., axis, None] * field.vorticity_hat
        derivative = np.fft.ifftn(derivative_hat, axes=(0, 1, 2)).real
        grad_sq += float(np.mean(np.sum(derivative * derivative, axis=-1)))
    e1 = 0.5 * float(np.mean(np.sum(omega * omega, axis=-1)))
    production = float(np.mean(np.einsum("...i,...ij,...j->...", omega, strain, omega)))
    return EnstrophyDiagnostics(e1, grad_sq, production, -viscosity * grad_sq,
                                production - viscosity * grad_sq)
