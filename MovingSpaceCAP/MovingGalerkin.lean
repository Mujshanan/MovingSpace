import Mathlib

/-!
# CAP theorem 1: differentiated finite-dimensional Galerkin system

This file formalizes the finite-dimensional algebraic derivative identities
using square real matrices. It is a proof core, not yet the exact rectangular
matrix/vector API used by the numerical producer.

The transpose specialization W = Vᵀ, the local inverse/solution-map theorem,
and the correspondence to the producer's column-vector arrays remain
separate formalization obligations. No PDE regularity, numerical assembly,
or floating-point claims are made here.
-/

namespace MovingSpaceCAP

abbrev Mat (n : ℕ) := Matrix (Fin n) (Fin n) ℝ

/-- Differentiate a pointwise square-matrix equation K(t) * q(t) = r(t). -/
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

/-- Product rule for a three-factor square-matrix product. -/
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

/-- Product rule for the reduced-load algebraic pattern. -/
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

/-- Product rule for the reconstructed-state algebraic pattern. -/
theorem differentiated_reconstructed_state
    {n : ℕ}
    (g V q : ℝ → Mat n)
    (gdot Vdot qdot : Mat n)
    (t₀ : ℝ)
    (hg : HasDerivAt g gdot t₀)
    (hV : HasDerivAt V Vdot t₀)
    (hq : HasDerivAt q qdot t₀) :
    HasDerivAt (fun t => g t + V t * q t)
      (gdot + Vdot * q t₀ + V t₀ * qdot) t₀ := by
  have hVq := hV.mul hq
  have hsum := hg.add hVq
  convert hsum using 1 <;> simp [add_assoc]

/-- Matrix action on a vector, expanded as a finite coordinate sum. -/
def matrixAction {n : ℕ}
    (K : Matrix (Fin n) (Fin n) ℝ)
    (q : Fin n → ℝ) (i : Fin n) : ℝ :=
  ∑ j : Fin n, K i j * q j

/--
Componentwise derivative of a matrix-vector action. Derivatives are assumed
entrywise, so this lemma does not rely on a rectangular matrix multiplication
instance or a normed-algebra product rule.
-/
theorem differentiated_matrix_action_component
    {n : ℕ}
    (K Kdot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (q qdot : ℝ → Fin n → ℝ)
    (t₀ : ℝ) (i : Fin n)
    (hK : ∀ a b, HasDerivAt (fun t => K t a b) (Kdot t₀ a b) t₀)
    (hq : ∀ b, HasDerivAt (fun t => q t b) (qdot t₀ b) t₀) :
    HasDerivAt (fun t => matrixAction (K t) (q t) i)
      (∑ j : Fin n,
        (Kdot t₀ i j * q t₀ j + K t₀ i j * qdot t₀ j)) t₀ := by
  have hterms :
      ∀ j ∈ Finset.univ,
        HasDerivAt (fun t => K t i j * q t j)
          (Kdot t₀ i j * q t₀ j + K t₀ i j * qdot t₀ j) t₀ := by
    intro j hj
    exact (hK i j).mul (hq j)
  have hsum := HasDerivAt.fun_sum hterms
  simpa [matrixAction] using hsum

/--
Differentiate K(t) q(t) = r(t) component by component. This is the
producer-shaped finite-dimensional vector identity, expressed through the
finite-sum definition of matrix action.
-/
theorem differentiated_vector_system_component
    {n : ℕ}
    (K Kdot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (q qdot r rdot : ℝ → Fin n → ℝ)
    (t₀ : ℝ) (i : Fin n)
    (hK : ∀ a b, HasDerivAt (fun t => K t a b) (Kdot t₀ a b) t₀)
    (hq : ∀ b, HasDerivAt (fun t => q t b) (qdot t₀ b) t₀)
    (hr : HasDerivAt (fun t => r t i) (rdot t₀ i) t₀)
    (heq : ∀ t a, matrixAction (K t) (q t) a = r t a) :
    (∑ j : Fin n,
      (Kdot t₀ i j * q t₀ j + K t₀ i j * qdot t₀ j)) =
        rdot t₀ i := by
  have hsys := differentiated_matrix_action_component K Kdot q qdot t₀ i hK hq
  have hfun :
      (fun t => matrixAction (K t) (q t) i) = (fun t => r t i) :=
    funext fun t => heq t i
  rw [hfun] at hsys
  exact hsys.unique hr


end MovingSpaceCAP
