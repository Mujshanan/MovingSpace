# ICITECH A1 — material-point verification (V0.1)

## Scope

OpenSeesPy material-point tests for the proposed uniaxial concrete and reinforcing-steel definitions. This is a constitutive implementation/sanity check only; it is **not** an RC section or beam validation.

## Executed environment

- Deepnote notebook: ICITECH-A1 Material Verification
- OpenSeesPy installed successfully in the notebook environment
- Run ID: 1ffc21c4-fd7e-442f-afcf-976c3828a856
- Execution status: success
- Checks: **13/13 passed**
- Stress–strain records: 2,662

## Inputs and assumptions

Experimental concrete inputs:
- (f_{cm}=39.75) MPa
- (E_c=30,275) MPa
- (f_{ctm}=3.25) MPa

Derived concrete peak strain:
- (arepsilon_{c0}=-2f_{cm}/E_c=-0.002625929)

Explicit, provisional Concrete02 assumptions:
- (f_{pcu}=-7.95) MPa (20% of peak compression strength)
- (arepsilon_u=-0.006)
- (lambda=0.10)
- (E_{ts}=1.0\times10^6) MPa is a placeholder solely to instantiate the material. Tensile softening is not validated.

Experimental reinforcing-steel yield strengths:
- D8: 518 MPa
- D10: 526 MPa
- D12: 529 MPa
- D20: 579 MPa
- D25: 579 MPa

Provisional Steel02 assumptions:
- (E_s=200,000) MPa
- (b=0.01), (R_0=15), (cR_1=0.925), (cR_2=0.15)

## Checks performed

- Concrete02 initial tangent equals 30,275 MPa.
- Concrete02 sampled peak compression equals 39.75 MPa.
- Steel02 initial tangent equals 200,000 MPa for all five bar grades.
- Stress at the nominal (f_y/E_s) strain lies within a deliberately broad ±20% sanity band. Steel02 has a smooth transition, so this is not an exact yield-point test.
- All sampled stresses and tangents are finite.
- Steel tension and reversal paths were executed and plotted in the Deepnote notebook.

## Interpretation and limitations

The 13 passing checks establish that the selected OpenSeesPy material definitions instantiate and reproduce the specified initial tangents and peak compressive strength under the tested paths. They do **not** establish that the assumed constitutive parameters represent the physical specimen.

Not yet verified:
1. Concrete tensile softening or fracture-energy regularization.
2. Mesh-objective cracking behaviour.
3. Confinement and bond-slip.
4. RC section response.
5. ICITECH A1 load–deflection response or shear-compression failure mode.

Do not use this V0.1 material setup as a calibrated or experimentally validated concrete model. The next stage is fracture-energy-based tensile regularization and section-level checks.

## Reproduction

From this directory:

```bash
pip install openseespy
python icitech_a1_material_point_tests.py
```

The script writes the two CSV outputs under `results/`.
