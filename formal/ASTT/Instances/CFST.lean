import Mathlib
import ASTT.Core.CertifiedStep

namespace ASTT.Instances.CFST

/-- Generalized section state: axial strain and curvature coordinates.
The two coordinates are represented as a function on Fin 2 to keep the
adapter compatible with the ASTT state interface. -/
abbrev State := Fin 2 → ℝ

def stateNorm (x : State) : ℝ := max |x 0| |x 1|

def stateDistance (x y : State) : ℝ :=
  stateNorm (fun i => x i - y i)

lemma stateNorm_nonneg (x : State) : 0 ≤ stateNorm x := by
  unfold stateNorm
  exact le_trans (abs_nonneg (x 0)) (le_max_left _ _)

/-- Initial discrete fibre-section data. The constitutive law in this
prototype is linear elastic; fc, fy, Es, D and t are retained as model
metadata, but concrete crushing, steel yielding, confinement and local
buckling are not yet represented by this law. -/
structure FibreSection (n : ℕ) where
  area : Fin n → ℝ
  yCoord : Fin n → ℝ
  modulus : Fin n → ℝ
  fc : ℝ
  fy : ℝ
  Es : ℝ
  D : ℝ
  t : ℝ
  area_nonneg : ∀ i, 0 ≤ area i
  modulus_nonneg : ∀ i, 0 ≤ modulus i

/-- Linear elastic fibre stress for the selected discrete model. -/
def constitutive (modulus strain : ℝ) : ℝ := modulus * strain

def fibreStrain (q : State) (y : ℝ) : ℝ := q 0 + y * q 1

/-- Axial-force and bending-moment residuals of the discrete fibre section.
The first state coordinate is axial strain and the second is curvature. -/
def sectionResidual {n : ℕ} (sec : FibreSection n)
    (targetN targetM : ℝ) (q : State) : State :=
  fun i =>
    if i = 0 then
      (∑ f : Fin n,
        constitutive (sec.modulus f) (fibreStrain q (sec.yCoord f)) *
          sec.area f) - targetN
    else
      (∑ f : Fin n,
        constitutive (sec.modulus f) (fibreStrain q (sec.yCoord f)) *
          sec.area f * sec.yCoord f) - targetM

def coordinate (y : ℝ) (i : Fin 2) : ℝ :=
  if i = 0 then 1 else y

/-- Consistent tangent of the linear-elastic discrete fibre model. -/
def tangentStiffness {n : ℕ} (sec : FibreSection n)
    (i j : Fin 2) : ℝ :=
  ∑ f : Fin n,
    sec.modulus f * sec.area f *
      coordinate (sec.yCoord f) i * coordinate (sec.yCoord f) j

/-- Abstract equilibrium contract for a chosen fibre-section discretization. -/
structure SectionEquilibrium {n : ℕ} (sec : FibreSection n)
    (targetN targetM : ℝ) where
  residual : State → State
  residual_matches : ∀ q, residual q = sectionResidual sec targetN targetM q

/-- A posteriori certificate for the computed solution of the discrete
section-equilibrium equations. The stability estimate is an explicit adapter
obligation; it is not inferred merely from the existence of a tangent matrix. -/
structure CertifiedSectionSolution {n : ℕ} (sec : FibreSection n)
    (targetN targetM : ℝ) where
  computed : State
  exactRoot : State
  residualUpper : ℝ
  inverseUpper : ℝ
  errorUpper : ℝ
  hResidualNonneg : 0 ≤ residualUpper
  hInverseNonneg : 0 ≤ inverseUpper
  hExactRoot :
    sectionResidual sec targetN targetM exactRoot = fun _ => 0
  hResidualBound :
    stateNorm (sectionResidual sec targetN targetM computed) ≤ residualUpper
  hStability :
    stateDistance computed exactRoot ≤
      inverseUpper * stateNorm (sectionResidual sec targetN targetM computed)
  hErrorBound : inverseUpper * residualUpper ≤ errorUpper

/-- Certified error enclosure for the discrete section solution. -/
theorem section_solution_certified {n : ℕ}
    (sec : FibreSection n) (targetN targetM : ℝ)
    (sol : CertifiedSectionSolution sec targetN targetM) :
    stateDistance sol.computed sol.exactRoot ≤ sol.errorUpper := by
  calc
    stateDistance sol.computed sol.exactRoot ≤
        sol.inverseUpper *
          stateNorm (sectionResidual sec targetN targetM sol.computed) :=
      sol.hStability
    _ ≤ sol.inverseUpper * sol.residualUpper :=
      mul_le_mul_of_nonneg_left sol.hResidualBound sol.hInverseNonneg
    _ ≤ sol.errorUpper := sol.hErrorBound

/-- Adapter from the CFST discrete section certificate to the common
ASTT CertifiedStep contract. The residual field is the stability-propagated
residual contribution inverseUpper * residualUpper. The generic contraction
factor is zero because this adapter uses a direct stability estimate rather
than a Neumann fixed-point argument. -/
def cfstCertifiedStep {n : ℕ}
    (sec : FibreSection n) (targetN targetM : ℝ)
    (sol : CertifiedSectionSolution sec targetN targetM)
    (budgetUsed budgetCap tolerance : ℝ)
    (hBudgetUsed : 0 ≤ budgetUsed)
    (hBudgetCap : 0 ≤ budgetCap)
    (hWithinBudget : budgetUsed ≤ budgetCap)
    (hWithinTolerance : sol.errorUpper ≤ tolerance) :
    ASTT.Core.CertifiedStep := by
  refine
    { err := stateDistance sol.computed sol.exactRoot
      certBound := sol.errorUpper
      rho := 0
      residual := sol.inverseUpper * sol.residualUpper
      enclosureRadius := 0
      budgetUsed := budgetUsed
      budgetCap := budgetCap
      tolerance := tolerance
      hErrNonneg := stateNorm_nonneg _
      hCertBoundNonneg := le_trans
        (mul_nonneg sol.hInverseNonneg sol.hResidualNonneg)
        sol.hErrorBound
      hRhoNonneg := by norm_num
      hRhoContractive := by norm_num
      hResidualNonneg := mul_nonneg sol.hInverseNonneg sol.hResidualNonneg
      hEnclosureNonneg := by norm_num
      hBudgetNonneg := hBudgetUsed
      hBudgetCapNonneg := hBudgetCap
      hErrBound := section_solution_certified sec targetN targetM sol
      hCertBoundFormula := by
        simpa using sol.hErrorBound
      hCertifiedWithinTolerance := hWithinTolerance }

theorem cfst_step_is_correct {n : ℕ}
    (sec : FibreSection n) (targetN targetM : ℝ)
    (sol : CertifiedSectionSolution sec targetN targetM)
    (budgetUsed budgetCap tolerance : ℝ)
    (hBudgetUsed : 0 ≤ budgetUsed)
    (hBudgetCap : 0 ≤ budgetCap)
    (hWithinBudget : budgetUsed ≤ budgetCap)
    (hWithinTolerance : sol.errorUpper ≤ tolerance) :
    ASTT.Core.checkCertifiedStep
      (cfstCertifiedStep sec targetN targetM sol budgetUsed budgetCap
        tolerance hBudgetUsed hBudgetCap hWithinBudget hWithinTolerance) =
      ASTT.Core.CheckResult.correct := by
  simp [ASTT.Core.checkCertifiedStep, cfstCertifiedStep, hWithinBudget,
    hWithinTolerance]

end ASTT.Instances.CFST
