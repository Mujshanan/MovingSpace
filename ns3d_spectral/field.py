"""Validated periodic 3D Fourier fields.

Convention: NumPy's unnormalised forward FFT and 1/N^3 inverse FFT
on a 2*pi-periodic cube, with integer wave numbers.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray

@dataclass(frozen=True)
class SpectralField3D:
    """Cubic-grid, divergence-free velocity field in Fourier space."""
    velocity_hat: NDArray
    reality_tol: float = 1e-10
    divergence_tol: float = 1e-10

    def __post_init__(self):
        u = np.asarray(self.velocity_hat, dtype=np.complex128)
        if u.ndim != 4 or u.shape[-1] != 3 or len(set(u.shape[:3])) != 1:
            raise ValueError("velocity_hat must have shape (N, N, N, 3)")
        if u.shape[0] < 4:
            raise ValueError("grid size N must be at least 4")
        if not np.isfinite(u.real).all() or not np.isfinite(u.imag).all():
            raise ValueError("velocity_hat must be finite")
        if not (np.isfinite(self.reality_tol) and self.reality_tol > 0):
            raise ValueError("reality_tol must be finite and positive")
        if not (np.isfinite(self.divergence_tol) and self.divergence_tol > 0):
            raise ValueError("divergence_tol must be finite and positive")
        object.__setattr__(self, "velocity_hat", u.copy())
        if self.reality_residual() > self.reality_tol:
            raise ValueError("Fourier field violates Hermitian reality symmetry")
        if self.divergence_residual() > self.divergence_tol:
            raise ValueError("velocity field is not sufficiently divergence-free")

    @classmethod
    def from_velocity(cls, velocity: NDArray, **kwargs):
        u = np.asarray(velocity, dtype=np.float64)
        if u.ndim != 4 or u.shape[-1] != 3 or len(set(u.shape[:3])) != 1:
            raise ValueError("velocity must have shape (N, N, N, 3)")
        if not np.isfinite(u).all():
            raise ValueError("velocity must be finite")
        return cls(np.fft.fftn(u, axes=(0, 1, 2)), **kwargs)

    @property
    def n(self):
        return int(self.velocity_hat.shape[0])

    @property
    def wave_numbers(self):
        return np.fft.fftfreq(self.n) * self.n

    @property
    def wavevector_grid(self):
        k = self.wave_numbers
        return np.stack(np.meshgrid(k, k, k, indexing="ij"), axis=-1)

    def reality_residual(self):
        idx = (-np.arange(self.n)) % self.n
        reflected = self.velocity_hat[np.ix_(idx, idx, idx, np.arange(3))]
        scale = max(float(np.max(np.abs(self.velocity_hat))), 1.0)
        return float(np.max(np.abs(reflected - np.conjugate(self.velocity_hat))) / scale)

    def divergence_residual(self):
        div = np.sum(self.wavevector_grid * self.velocity_hat, axis=-1)
        scale = max(float(np.max(np.linalg.norm(self.wavevector_grid, axis=-1)
                                 * np.linalg.norm(self.velocity_hat, axis=-1))), 1.0)
        return float(np.max(np.abs(div)) / scale)

    @property
    def vorticity_hat(self):
        return 1j * np.cross(self.wavevector_grid, self.velocity_hat)

    @property
    def strain_hat(self):
        k, u = self.wavevector_grid, self.velocity_hat
        return 0.5j * (k[..., :, None] * u[..., None, :]
                       + u[..., :, None] * k[..., None, :])

    def velocity(self):
        return np.fft.ifftn(self.velocity_hat, axes=(0, 1, 2)).real

    def vorticity(self):
        return np.fft.ifftn(self.vorticity_hat, axes=(0, 1, 2)).real

    def strain(self):
        return np.fft.ifftn(self.strain_hat, axes=(0, 1, 2)).real

    def support(self, atol=1e-12):
        if not np.isfinite(atol) or atol < 0:
            raise ValueError("atol must be finite and non-negative")
        mag = np.linalg.norm(self.vorticity_hat, axis=-1)
        return [tuple(int(x) for x in idx) for idx in np.argwhere(mag > atol)]
