import Mathlib

/-!
# CBSM v0.2.1: formal core

This module formalizes the algebraic cage identities, the scalar margin
implication used in the geometric perturbation argument, the uniform-step
trace budget, and the two-level verifier decision contract.

Scope boundary:
* The geometric theorem concludes a positive lower bound for the candidate
  minimum-stretch quantity. It does not identify that quantity with a matrix
  determinant. Orientation preservation remains a separate obligation.
* The operator enclosure and physical-entropy/cryptographic protocol are
  not formalized here.
-/

namespace MovingSpaceFormal
namespace CBSM

/-- A cage has a coefficient extraction map and a reconstruction map. -/
structure Cage (H Theta : Type*)
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta] where
  P : H →ₗ[ℝ] Theta
  R : Theta →ₗ[ℝ] H
  exact_reproduction : ∀ θ, P (R θ) = θ

/-- The unresolved component after projection onto the cage. -/
def residual {H Theta : Type*}
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta]
    (c : Cage H Theta) (du : H) : H :=
  du - c.R (c.P du)

/-- Exact reconstruction plus residual gives the original displacement. -/
theorem cage_decomposition {H Theta : Type*}
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta]
    (c : Cage H Theta) (du : H) :
    c.R (c.P du) + c.residual du = du := by
  simp [residual]

/-- The cage residual is invisible to coefficient extraction. -/
theorem residual_in_kernel {H Theta : Type*}
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta]
    (c : Cage H Theta) (du : H) :
    c.P (c.residual du) = 0 := by
  simp [residual, c.exact_reproduction]

/-- Scalar data for the geometric perturbation argument.
    The minimum-stretch perturbation estimate is an explicit hypothesis. -/
structure GeomTransition where
  s : ℝ
  sc : ℝ
  deltaF : ℝ
  sigmaA : ℝ
  sigmaB : ℝ
  sc_pos : 0 < sc
  sc_le_s : sc ≤ s
  s_le_sigmaA : s ≤ sigmaA
  deltaF_nonneg : 0 ≤ deltaF
  deltaF_lt_sc : deltaF < sc
  perturbation_lower : sigmaA - deltaF ≤ sigmaB

/-- The candidate minimum-stretch lower bound is strictly positive. -/
theorem candidate_min_stretch_pos (t : GeomTransition) :
    0 < t.sigmaB := by
  have hmargin : 0 < t.s - t.deltaF := by
    linarith [t.sc_pos, t.sc_le_s, t.deltaF_lt_sc]
  linarith [t.s_le_sigmaA, t.perturbation_lower]

/-- Uniform per-step reservation implies the step-count bound. -/
theorem trace_budget (n : ℕ) (r B : ℝ)
    (hr : 0 < r) (hbudget : (n : ℝ) * r ≤ B) :
    (n : ℝ) ≤ B / r := by
  rw [le_div_iff₀ hr]
  exact hbudget

/-- The verifier distinguishes mathematical acceptance from physical binding. -/
inductive Decision where
  | reject
  | acceptLevel1
  | acceptLevel2
  deriving DecidableEq, Repr

/-- Level 1 requires signature, mathematical, and trace checks.
    Level 2 additionally requires the physical-binding check. -/
def verifier (signatureOK mathOK traceOK entropyOK : Bool) : Decision :=
  if signatureOK && mathOK && traceOK then
    if entropyOK then Decision.acceptLevel2 else Decision.acceptLevel1
  else
    Decision.reject

/-- Every accepted certificate has passed the three core checks. -/
theorem verifier_core_sound
    (signatureOK mathOK traceOK entropyOK : Bool)
    (h : verifier signatureOK mathOK traceOK entropyOK =
      Decision.acceptLevel1 ∨
      verifier signatureOK mathOK traceOK entropyOK =
      Decision.acceptLevel2) :
    signatureOK = true ∧ mathOK = true ∧ traceOK = true := by
  by_cases hc : signatureOK && mathOK && traceOK = true
  · have hparts := Bool.and_eq_true.mp hc
    rcases hparts with ⟨hs, hmt⟩
    have hparts' := Bool.and_eq_true.mp hmt
    exact ⟨hs, hparts'.1, hparts'.2⟩
  · simp [verifier, hc] at h

/-- Level 2 acceptance additionally certifies that the entropy gate passed. -/
theorem verifier_level2_sound
    (signatureOK mathOK traceOK entropyOK : Bool)
    (h : verifier signatureOK mathOK traceOK entropyOK =
      Decision.acceptLevel2) :
    signatureOK = true ∧ mathOK = true ∧
      traceOK = true ∧ entropyOK = true := by
  have hcore := verifier_core_sound signatureOK mathOK traceOK entropyOK
    (Or.inr h)
  have hent : entropyOK = true := by
    by_cases he : entropyOK = true
    · exact he
    · simp [verifier, he] at h
  exact ⟨hcore.1, hcore.2.1, hcore.2.2, hent⟩

/-- Level 1 acceptance is explicitly the non-physically-bound path. -/
theorem verifier_level1_sound
    (signatureOK mathOK traceOK entropyOK : Bool)
    (h : verifier signatureOK mathOK traceOK entropyOK =
      Decision.acceptLevel1) :
    signatureOK = true ∧ mathOK = true ∧
      traceOK = true ∧ entropyOK = false := by
  have hcore := verifier_core_sound signatureOK mathOK traceOK entropyOK
    (Or.inl h)
  have hent : entropyOK = false := by
    by_cases he : entropyOK = true
    · simp [verifier, he] at h
    · exact Bool.eq_false_of_not_eq_true he
  exact ⟨hcore.1, hcore.2.1, hcore.2.2, hent⟩


/-- Reconstructing a cage displacement has zero residual. -/
theorem residual_reconstruction_eq_zero
    {H Theta : Type*}
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta]
    (c : Cage H Theta) (theta : Theta) :
    c.residual (c.R theta) = 0 := by
  simp [residual, c.exact_reproduction]

/-- Adding any exactly representable cage displacement does not change
    the residual component. -/
theorem residual_invariant_under_cage_shift
    {H Theta : Type*}
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta]
    (c : Cage H Theta) (du : H) (theta : Theta) :
    c.residual (du + c.R theta) = c.residual du := by
  simp [residual, map_add, c.exact_reproduction]

/-- Coefficient extraction changes by exactly the added cage coordinate. -/
theorem projection_shift
    {H Theta : Type*}
    [AddCommGroup H] [Module ℝ H]
    [AddCommGroup Theta] [Module ℝ Theta]
    (c : Cage H Theta) (du : H) (theta : Theta) :
    c.P (du + c.R theta) = c.P du + theta := by
  simp [map_add, c.exact_reproduction]


/-- Pointwise minimum-stretch perturbation inequality.

If the anchor map sends a fixed vector to a vector of norm at least s,
and the candidate image differs from the anchor image by at most delta,
then the candidate image has norm at least s - delta. This is the
reverse-triangle step; obtaining the perturbation bound from an operator
norm enclosure is a separate obligation. -/
theorem pointwise_min_stretch_perturbation
    {E : Type*} [NormedAddCommGroup E]
    (A B : E → E) (x : E) (s delta : ℝ)
    (h_anchor : s ≤ ‖A x‖)
    (h_perturb : ‖A x - B x‖ ≤ delta) :
    s - delta ≤ ‖B x‖ := by
  have h_reverse := norm_sub_norm_le (A x) (B x)
  linarith

end CBSM
end MovingSpaceFormal
