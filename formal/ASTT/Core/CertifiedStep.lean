import Mathlib.Data.Real.Basic

namespace ASTT.Core

/-- Outcome of a governance-gated certification check. -/
inductive CheckResult where
  | correct
  | abstain
  | reject
  deriving DecidableEq, Repr

/-- Numerical certificate payload for one proposed computational step.
The adapter supplies the mathematical witnesses; the checker only accepts
when the certified error envelope is within tolerance and the governance
budget has not been exceeded. -/
structure CertifiedStep where
  err : ℝ
  certBound : ℝ
  rho : ℝ
  residual : ℝ
  enclosureRadius : ℝ
  budgetUsed : ℝ
  budgetCap : ℝ
  tolerance : ℝ
  hErrNonneg : 0 ≤ err
  hCertBoundNonneg : 0 ≤ certBound
  hRhoNonneg : 0 ≤ rho
  hRhoContractive : rho < 1
  hResidualNonneg : 0 ≤ residual
  hEnclosureNonneg : 0 ≤ enclosureRadius
  hBudgetNonneg : 0 ≤ budgetUsed
  hBudgetCapNonneg : 0 ≤ budgetCap
  hErrBound : err ≤ certBound
  hCertBoundFormula : certBound ≤ residual / (1 - rho) + enclosureRadius
  hCertifiedWithinTolerance : certBound ≤ tolerance

/-- The checker abstains on budget exhaustion; otherwise it rejects a
certificate whose contraction or tolerance condition is not established. -/
def checkCertifiedStep (c : CertifiedStep) : CheckResult :=
  if c.budgetUsed > c.budgetCap then
    CheckResult.abstain
  else if c.rho < 1 ∧ c.certBound ≤ c.tolerance then
    CheckResult.correct
  else
    CheckResult.reject

/-- A CORRECT result entails the requested error tolerance. -/
theorem certifiedStep_sound (c : CertifiedStep)
    (h : checkCertifiedStep c = CheckResult.correct) :
    c.err ≤ c.tolerance := by
  have hBudget : ¬ c.budgetUsed > c.budgetCap := by
    by_contra hBudget
    simp [checkCertifiedStep, hBudget] at h
  have hBound : c.rho < 1 ∧ c.certBound ≤ c.tolerance := by
    by_contra hBound
    simp [checkCertifiedStep, hBudget, hBound] at h
  exact le_trans c.hErrBound hBound.2

/-- A budget-exhausted check cannot return CORRECT. -/
theorem budget_exhaustion_abstains (c : CertifiedStep)
    (h : c.budgetUsed > c.budgetCap) :
    checkCertifiedStep c = CheckResult.abstain := by
  simp [checkCertifiedStep, h]

end ASTT.Core
