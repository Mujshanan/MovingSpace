# ns3d_spectral

Optional 3D incompressible-flow spectral diagnostics for MovingSpace.

## Mathematical scope

The module is organized around the vorticity equation, the enstrophy balance, and an exact ordered low/high Fourier-triad partition. The full mathematical conventions, identities, proof of partition completeness, ASTT representation descriptor, and verification obligations are documented in [MATHEMATICAL_FORMULATION.md](MATHEMATICAL_FORMULATION.md).

## Included

- Validated periodic cubic Fourier velocity fields.
- Hermitian reality and incompressibility residuals.
- Vorticity and strain Fourier operators.
- Enstrophy, palinstrophy and vortex-stretching diagnostics.
- Explicit eight-way ordered L/H triad partition.
- ASTT representation-change metadata that does not declare admissibility.

The module is independent of the structural-mechanics core and has no GHRS controller dependency.

## Fourier convention

The domain is [0, 2*pi)^3. The forward transform is NumPy's unnormalised fftn; the inverse is ifftn with standard 1/N^3 normalization. Wave numbers are integer modes. Velocity arrays have shape (N,N,N,3).

The present differentiation implementation is intended for modes away from even-grid Nyquist planes. Until a real-valued Nyquist differentiation convention is implemented and tested, use odd grid sizes or ensure Nyquist planes are unoccupied.

## Minimal use

    import numpy as np
    from ns3d_spectral import SpectralField3D, enstrophy_diagnostics

    velocity = np.zeros((8, 8, 8, 3))
    field = SpectralField3D.from_velocity(velocity)
    diagnostics = enstrophy_diagnostics(field, viscosity=0.01)

Inputs are rejected if reality or divergence tolerances fail. No silent projection is performed.

## Limitations

This is a snapshot diagnostic layer, not a time integrator, turbulence closure, stability certificate, continuum estimate, or Navier-Stokes regularity result. A computed HH contribution or budget is not proof of a universal HH inequality. ASTT transition metadata records changes but does not decide admissibility.

## Tests

Run from the repository root: python -m unittest discover -s tests -v
