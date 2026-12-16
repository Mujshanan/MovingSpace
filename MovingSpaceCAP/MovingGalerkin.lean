import Mathlib

/-!
# CAP theorem 1: differentiated finite-dimensional Galerkin system

This first formalization isolates the product-rule core in a finite-dimensional
matrix algebra. The test-space basis transpose is represented by an independent
matrix-valued function W; an adapter document records the intended
specialization W(t) = V(t)ᵀ.

The matrix-valued right-hand side is a proof-core generalization. A dedicated
Fin n → ℝ column-vector specialization remains a follow-up formalization task.
No PDE regularity, numerical assembly, or floating-point claims are made here.
-/

open Filter

namespace MovingSpaceCAP

abbrev Mat (n : ℕ) := Matrix (Fin n) (Fin n) ℝ

/-- Differentiate a pointwise matrix equation K(t) * q(t) = r(t). -/
theorem differentiated_matrix_system
    {n : ℕ}
    (K q r : ℝ → Mat n)
    (Kdot qdot rdot : Mat n)
    (t₀ : ℝ)
    (hK : HasDerivAt K Kdot t₀)
    (hq : HasDerivAt q qdot t₀)
    (hr : HasDerivAt r rdot t₀)
    (heq : ∀ t, K t * q t = r t) :
    Kdot * q t₀ + K t₀ * qdot = rdot := by
  have hprod :
      HasDerivAt (fun t => K t * q t)
        (Kdot * q t₀ + K t₀ * qdot) t₀ := hK.mul hq
  have hfun : (fun t => K t * q t) = r := funext heq
  rw [hfun] at hprod
  exact hprod.unique hr

/-- Product rule for a three-factor matrix product, the algebraic pattern
used by K(t) = V(t)ᵀ A(t) V(t). -/
theorem differentiated_triple_product
    {n : ℕ}
    (W A V : ℝ → Mat n)
    (Wdot Adot Vdot : Mat n)
    (t₀ : ℝ)
    (hW : HasDerivAt W Wdot t₀)
    (hA : HasDerivAt A Adot t₀)
    (hV : HasDerivAt V Vdot t₀) :
    HasDerivAt (fun t => W t * A t * V t)
      (Wdot * A t₀ * V t₀ +
       W t₀ * Adot * V t₀ +
       W t₀ * A t₀ * Vdot) t₀ := by
  have hWA := hW.mul hA
  have hWAV := hWA.mul hV
  convert hWAV using 1 <;> simp [mul_assoc, add_mul, mul_add, add_assoc]

/-- Product rule for the reduced load W(t) * (f(t) - A(t) * g(t)). -/
theorem differentiated_reduced_load
    {n : ℕ}
    (W f A g : ℝ → Mat n)
    (Wdot fdot Adot gdot : Mat n)
    (t₀ : ℝ)
    (hW : HasDerivAt W Wdot t₀)
    (hf : HasDerivAt f fdot t₀)
    (hA : HasDerivAt A Adot t₀)
    (hg : HasDerivAt g gdot t₀) :
    HasDerivAt (fun t => W t * (f t - A t * g t))
      (Wdot * (f t₀ - A t₀ * g t₀) +
       W t₀ * (fdot - Adot * g t₀ - A t₀ * gdot)) t₀ := by
  have hAg := hA.mul hg
  have hinner := hf.sub hAg
  have houter := hW.mul hinner
  convert houter using 1 <;> simp [mul_assoc, sub_mul, mul_sub, add_assoc]

end MovingSpaceCAP
