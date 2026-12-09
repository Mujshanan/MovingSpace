import Mathlib.Analysis.InnerProductSpace.Basic

/-!
# PEDAT-V04A formalization: orthogonal component-combination lemma

This file formalizes the final Hilbert-space norm-combination step used by
PEDAT-V04A. It does not yet formalize differentiability, Galerkin
orthogonality, closure extension, or the localized operator-derivative bound.
-/

namespace MovingSpaceFormal

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

/-- Orthogonal components are bounded by the root-sum-square of component bounds. -/
theorem pedat_orthogonal_component_bound
    (p q : E) (a b : ℝ)
    (horth : inner ℝ p q = 0)
    (hp : ‖p‖ ≤ a)
    (hq : ‖q‖ ≤ b) :
    ‖p + q‖ ≤ Real.sqrt (a ^ 2 + b ^ 2) := by
  have ha : 0 ≤ a := le_trans (norm_nonneg p) hp
  have hb : 0 ≤ b := le_trans (norm_nonneg q) hq
  rw [norm_add_eq_sqrt_iff_real_inner_eq_zero.mpr horth]
  apply Real.sqrt_le_sqrt
  nlinarith [sq_nonneg (a - ‖p‖), sq_nonneg (b - ‖q‖)]

/-- PEDAT's final estimate, conditional on its two component estimates. -/
theorem pedat_error_sensitivity_bound
    (p q : E) (beta delta0 delta1 : ℝ)
    (horth : inner ℝ p q = 0)
    (hbeta : 0 ≤ beta)
    (hdelta0 : 0 ≤ delta0)
    (hdelta1 : 0 ≤ delta1)
    (hp : ‖p‖ ≤ beta * delta0)
    (hq : ‖q‖ ≤ delta1) :
    ‖p + q‖ ≤ Real.sqrt ((beta * delta0) ^ 2 + delta1 ^ 2) := by
  exact pedat_orthogonal_component_bound p q (beta * delta0) delta1
    horth hp hq

end MovingSpaceFormal
