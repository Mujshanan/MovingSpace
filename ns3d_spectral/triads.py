"""Eight-way ordered L/H Fourier triad partition of stretching production.

Roles are ordered: k is output vorticity, p is strain, q is input vorticity.
"""
from collections import defaultdict
import numpy as np
from .field import SpectralField3D

PATTERNS = ("LLL", "LLH", "LHL", "LHH", "HLL", "HLH", "HHL", "HHH")

def triad_production_by_pattern(field: SpectralField3D, cutoff: float, atol=1e-12):
    """Return eight ordered triad sums, normalized to physical-space means.

    Only exact represented Fourier triads are included; modulo-index aliases
    are excluded. This is a finite-dimensional diagnostic, not a PDE theorem.
    """
    if not np.isfinite(cutoff) or cutoff < 0:
        raise ValueError("cutoff must be finite and non-negative")
    if not np.isfinite(atol) or atol < 0:
        raise ValueError("atol must be finite and non-negative")
    n, kv = field.n, field.wave_numbers
    omega, strain = field.vorticity_hat, field.strain_hat
    modes = field.support(atol)
    sums = defaultdict(complex)

    def signed_mode(idx):
        return tuple(int(round(kv[i])) for i in idx)

    def is_high(mode):
        return np.linalg.norm(mode) > cutoff

    for k_idx in modes:
        km = signed_mode(k_idx)
        wk = omega[k_idx]
        for p_idx in modes:
            pm = signed_mode(p_idx)
            qm = tuple(-km[j] - pm[j] for j in range(3))
            q_idx = tuple(v % n for v in qm)
            # Require the exact represented wave vector, not a wrapped alias.
            if signed_mode(q_idx) != qm:
                continue
            if np.linalg.norm(omega[q_idx]) <= atol:
                continue
            pattern = "".join("H" if flag else "L"
                              for flag in (is_high(km), is_high(pm), is_high(qm)))
            sums[pattern] += np.dot(wk, strain[p_idx] @ omega[q_idx])

    normalization = float(n ** 9)
    return {key: float(np.real(sums[key]) / normalization) for key in PATTERNS}

def aggregate_symmetric_patterns(values):
    """Aggregate the eight exact patterns into four declared diagnostic groups."""
    missing = set(PATTERNS) - set(values)
    if missing:
        raise ValueError(f"missing pathway keys: {sorted(missing)}")
    return {
        "LLL": values["LLL"],
        "mixed_two_low": values["LLH"] + values["LHL"] + values["HLL"],
        "mixed_two_high": values["LHH"] + values["HLH"] + values["HHL"],
        "HHH": values["HHH"],
    }
