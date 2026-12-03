import csv
import math
from pathlib import Path
import openseespy.opensees as ops

# ICITECH A1 material-point tests. Units: MPa and dimensionless strain.
# Experimental inputs:
FC, EC, FT = 39.75, 30275.0, 3.25
STEEL_FY = {"D8": 518.0, "D10": 526.0, "D12": 529.0, "D20": 579.0, "D25": 579.0}

# Explicit assumptions; these are not experimental measurements.
EPS_C0 = -2.0 * FC / EC
FCU, EPS_U, LAMBDA = -0.20 * FC, -0.006, 0.10
ETS_PLACEHOLDER = 1.0e6  # Placeholder only; tensile softening is not validated.
ES, B = 200000.0, 0.01
R0, CR1, CR2 = 15.0, 0.925, 0.15

records, checks = [], []

def sample(material, stage, strain):
    ops.setStrain(float(strain))
    stress, tangent = float(ops.getStress()), float(ops.getTangent())
    records.append({"material": material, "stage": stage, "strain": float(strain),
                    "stress_MPa": stress, "tangent_MPa": tangent})
    return stress, tangent

def add_check(name, measured, target, tolerance, units):
    error = abs(measured - target) / max(abs(target), 1e-12)
    passed = error <= tolerance
    checks.append({"check": name, "measured": measured, "target": target,
                   "relative_error": error, "tolerance": tolerance,
                   "units": units, "passed": passed})
    print(f"{'PASS' if passed else 'FAIL'} | {name}: {measured:.6g} vs {target:.6g} {units}; rel.err={100*error:.4f}%")
    return passed

# Concrete02: compression and initial tangent only.
ops.wipe()
ops.uniaxialMaterial("Concrete02", 1, -FC, EPS_C0, FCU, EPS_U, LAMBDA, FT, ETS_PLACEHOLDER)
ops.testUniaxialMaterial(1)
_, ec0 = sample("Concrete02", "initial", 0.0)
eps_grid = {-0.010 * i / 400 for i in range(1, 401)}
eps_grid.add(EPS_C0)  # Include the exact specified peak strain.
peak_stress = 0.0
for eps in sorted(eps_grid, reverse=True):
    stress, _ = sample("Concrete02", "compression", eps)
    peak_stress = min(peak_stress, stress)

print("\nCONCRETE02")
print(f"Derived eps_c0 = {EPS_C0:.9f}; assumed fpcu = {FCU:.4f} MPa; assumed epsU = {EPS_U:.5f}")
add_check("Concrete initial tangent", ec0, EC, 0.01, "MPa")
add_check("Concrete peak compression magnitude", abs(peak_stress), FC, 0.01, "MPa")

# Steel02: each bar grade, nominal yield neighbourhood, monotonic tension and reversal.
for name, fy in STEEL_FY.items():
    ops.wipe()
    ops.uniaxialMaterial("Steel02", 1, fy, ES, B, R0, CR1, CR2)
    ops.testUniaxialMaterial(1)
    _, initial_tangent = sample(name, "initial", 0.0)
    eps_y = fy / ES
    stress_y, _ = sample(name, "yield_reference", eps_y)
    add_check(f"{name} initial tangent", initial_tangent, ES, 0.01, "MPa")
    yield_ratio = abs(stress_y) / fy
    yield_ok = 0.80 <= yield_ratio <= 1.20
    checks.append({"check": f"{name} stress near nominal yield strain",
                   "measured": abs(stress_y), "target": fy,
                   "relative_error": abs(yield_ratio - 1.0), "tolerance": 0.20,
                   "units": "MPa", "passed": yield_ok})
    print(f"{'PASS' if yield_ok else 'FAIL'} | {name} stress near nominal yield strain: {stress_y:.3f} MPa; fy={fy:.3f} MPa")
    for i in range(1, 151):
        sample(name, "tension", 0.015 * i / 150)
    for i in range(1, 301):
        sample(name, "reversal", 0.015 - 0.030 * i / 300)

finite_values = all(math.isfinite(r["stress_MPa"]) and math.isfinite(r["tangent_MPa"]) for r in records)
checks.append({"check": "All sampled stresses and tangents finite",
               "measured": finite_values, "target": True,
               "relative_error": 0.0 if finite_values else 1.0,
               "tolerance": 0.0, "units": "boolean", "passed": finite_values})

out = Path(__file__).resolve().parent / "results"
out.mkdir(exist_ok=True)
with (out / "material_point_stress_strain.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=records[0].keys()); w.writeheader(); w.writerows(records)
with (out / "material_point_checks.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=checks[0].keys()); w.writeheader(); w.writerows(checks)

passed, total = sum(bool(c["passed"]) for c in checks), len(checks)
print(f"\nSUMMARY: {passed}/{total} checks passed")
print(f"Stress-strain records: {len(records)}")
print(f"Results: {out.resolve()}")
print("LIMITATION: concrete tensile softening/fracture energy is NOT VERIFIED.")
print("LIMITATION: RC section and beam response/failure mode are NOT VERIFIED.")
ops.wipe()
if passed != total:
    raise AssertionError(f"Material-point checks failed: {passed}/{total}")
