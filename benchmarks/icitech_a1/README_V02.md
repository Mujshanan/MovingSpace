# ICITECH A1 — V0.2 fracture-energy and fibre-section study

## Execution record
- Deepnote project: ICITECH-A1 Material Verification
- Notebook run: `62c245fb-e108-44f4-a630-b57171205dcf`
- Run status: success
- Fracture-energy consistency: **12/12 passed**
- Fibre-section numerical traces: **12/12 passed**, 500 finite curvature increments each
- Concrete tensile material samples: 2,412
- Fibre-section trace rows: 6,000

## Scope
This version replaces the arbitrary Concrete02 tensile-softening placeholder with an explicit fracture-energy relation and explores aggregate-size and characteristic-length uncertainty. It also executes a preliminary zero-axial-load 2D fibre-section moment–curvature analysis.

This is a **numerical material/section study**, not validation of the full ICITECH A1 beam. A fibre-section moment–curvature model does not capture diagonal shear cracking, shear-compression failure, bond-slip, anchorage, support/load introduction or member-level shear-flexure interaction.

## Fracture-energy method
The CEB-style relation documented in FHWA concrete material-model guidance is
`G_F=G_{F0}(f'_c/10)^{0.7}`,
where `G_F0` depends on maximum aggregate size. The table values used are 2.5, 3.0 and 3.8 kPa-cm for aggregate-size scenarios 8, 16 and 32 mm. Conversion: 1 kPa-cm = 0.01 N/mm.

**Assumptions:** actual maximum aggregate size has not been recovered. The three sizes are scenarios only. Experimental mean strength `fcm=39.75 MPa` is used as a proxy for `f'c`; this is approximate and must be revisited if the test's cylinder/cube strength definition is clarified.

For linear tensile softening:
`G_F = 0.5 * ft * Lch * (eps_u - eps_0)`
and `Ets = ft^2 * Lch / (2 * G_F)`, with `eps_0=ft/Ec`. Characteristic lengths 50, 100, 200 and 330 mm are numerical scenarios, not measured crack-band lengths.

Estimated envelope:
- `G_F = 0.065686–0.099843 N/mm`
- `Ets = 2,644.8–26,532.3 MPa`
- Energy identity recovered to relative error below 4e-16 in every combination.

## Section geometry and reinforcement
Reported data used: width 305 mm, depth 552 mm, effective depth 472.5 mm, bottom reinforcement 3D20 + 3D25, top reinforcement 2D12 + 1D10.

Unresolved geometry is represented explicitly:
- six bottom bars placed at the effective-depth centroid and spread across the section width
- top reinforcement assigned a provisional 54 mm centroidal cover and spread across the width
- concrete modelled as unconfined over the entire section; no confinement enhancement inferred from stirrup diameter/spacing alone
- no axial force applied

These are sensitivity placeholders, not reconstructed as-built coordinates. Exact bar layering, cover, stirrup arrangement and confinement details must be confirmed.

## Section analysis results
The first Newton-only, larger-step section attempt failed after only 2–4 increments and was rejected. The revised analysis used smaller curvature increments and Newton line search. It completed 500 increments for all 12 scenarios, ending at curvature approximately `1.0e-4 1/mm`.

Across the 12 numerical scenarios, the maximum moment in the computed traces ranged approximately **587.78–589.02 kN·m**. This is the peak of the idealized fibre-section calculation, not the tested beam's peak capacity. The experimental beam failed in shear-compression, and this section model has no shear failure mechanism. Do not use this result to claim the beam should have carried this moment.

## Files
- `icitech_a1_v02_fracture_energy_section.py`: reproducible OpenSeesPy script
- `results_v02/fracture_energy_sweep.csv`: 12 parameter combinations
- `results_v02/concrete_tension_curves.csv`: 2,412 material samples
- `results_v02/section_moment_curvature.csv`: 6,000 moment–curvature samples
- `results_v02/section_summary.csv`: scenario-level convergence summary

## Next evidence required
1. Recover actual maximum aggregate size or measured fracture energy.
2. Recover exact bar coordinates, clear cover, stirrup geometry and tie spacing.
3. Obtain tensile test data or justify a calibrated fracture-energy interval.
4. Run section fibre/discretization sensitivity.
5. Add a shear-capable member model and compare against observed shear-compression failure.
6. Only then proceed to beam-level calibration/validation.

## References
- OpenSees, Concrete02: https://opensees.github.io/OpenSeesDocumentation/user/manual/material/uniaxialMaterials/Concrete02.html
- OpenSees, Fiber Section: https://opensees.github.io/OpenSeesDocumentation/user/manual/section/FiberSection.html
- FHWA-HRT-05-062, fracture-energy relation: https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/05062/chapt2c.cfm


## Artifact synchronization note
The executed raw section trace (`results_v02/section_moment_curvature.csv`, 6,000 rows) and the generated notebook plots remain in the Deepnote project workspace. The summary table and the other V0.2 script/results are committed here. The raw section trace was not copied into GitHub in this pass because the Deepnote file-transfer endpoint temporarily rate-limited the export; no synthetic or truncated substitute has been committed. Re-export the raw trace from the successful Deepnote run before treating this GitHub folder as a complete archival snapshot.
