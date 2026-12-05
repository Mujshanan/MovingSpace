"""Run with: python examples/spring_cube_quickstart.py"""
import movingspace as ms

model = ms.SpringCube(reference_kappa=1.0, interval_radius=0.1)

reference = model.solve(1.0)
updated = model.solve_woodbury(1.1)
candidate = ms.certify_compliance_sensitivity(model)

print("Reference compliance:", reference["compliance"])
print("Updated compliance:", updated["compliance"])
print("Direct/Woodbury state error:", updated["state_update_error"])
print("Compliance interval candidate:", candidate.lower, candidate.upper)
print("Status:", candidate.status.value)
print("Rigorous certificate:", candidate.rigorous)
