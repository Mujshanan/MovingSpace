"""ASTT-facing representation descriptor; it does not certify admissibility."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class SpectralRepresentation3D:
    grid_size: int
    k_max: float
    cutoff: float
    viscosity: float
    fourier_convention: str = "numpy-fftn-unscaled-forward-2pi-periodic"

    def __post_init__(self):
        if self.grid_size < 4:
            raise ValueError("grid_size must be at least 4")
        if not all(math.isfinite(x) for x in (self.k_max, self.cutoff, self.viscosity)):
            raise ValueError("spectral parameters must be finite")
        if self.k_max <= 0 or self.cutoff < 0 or self.viscosity <= 0:
            raise ValueError("require k_max>0, cutoff>=0, viscosity>0")
        if self.cutoff > self.k_max:
            raise ValueError("cutoff cannot exceed k_max")

    def transition_to(self, other):
        """Record changed representation fields; admissibility remains unassessed."""
        if not isinstance(other, SpectralRepresentation3D):
            raise TypeError("other must be SpectralRepresentation3D")
        names = ("grid_size", "k_max", "cutoff", "viscosity", "fourier_convention")
        changed = {name: (getattr(self, name), getattr(other, name))
                   for name in names if getattr(self, name) != getattr(other, name)}
        return {"source": self, "target": other, "changed_fields": changed,
                "requires_revalidation": bool(changed), "admissibility": "NOT_ASSESSED"}
