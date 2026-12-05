"""Optional 3D incompressible-flow spectral diagnostics for MovingSpace."""
from .field import SpectralField3D
from .diagnostics import enstrophy_diagnostics
from .triads import triad_production_by_pattern

__all__ = ["SpectralField3D", "enstrophy_diagnostics", "triad_production_by_pattern"]
