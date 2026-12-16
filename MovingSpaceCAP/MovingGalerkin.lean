import Mathlib

/-!
# CAP theorem 1: differentiated finite-dimensional moving-Galerkin system

Vectors are represented explicitly as single-column matrices. This keeps the
finite-dimensional vector dimensions visible in Lean's type system.

For a trial basis V : R → Mat n m, the reduced test map is W : R → Mat m n;
the Galerkin specialization is W(t) = (V(t))ᵀ. The lemmas below establish the
differentiated reduced system and its operator/load product rules.

This file does not establish differentiability of the solution map from
invertibility at one parameter. That local inverse/solution-map theorem is a
separate obligation. No PDE regularity, numerical assembly, or floating-point
claims are made here.
-/

namespace MovingSpaceCAP

/-- Real matrices with explicit row and column dimensions. -/
abbrev Mat (m n : ℕ) := Matrix (Fin m) (Fin n) ℝ

/-- A vector in R^n, represented as an n-by-1 matrix. -/
abbrev Vec (n : ℕ) := Mat n 1

/--
Differentiate the finite-dimensional vector system K(t) q(t) = r(t).
Here K is square, while q and r are explicitly column vectors.
-/
theorem differentiated_vector_system
    {m : ℕ}
    (K : ℝ → Mat m m)
    (q r : ℝ → Vec m)
    (Kdot : Mat m m)
    (qdot rdot : Vec m)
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

/--
Three-factor derivative for W(t) A(t) V(t), with the rectangular dimensions
used by a reduced Galerkin operator: W is m-by-n, A is n-by-n, V is n-by-m.
-/
theorem differentiated_reduced_operator
    {m n : ℕ}
    (W : ℝ → Mat m n)
    (A : ℝ → Mat n n)
    (V : ℝ → Mat n m)
    (Wdot : Mat m n)
    (Adot : Mat n n)
    (Vdot : Mat n m)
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

/--
Derivative of the reduced load W(t) (f(t) - A(t) g(t)), where f and g
are n-dimensional column vectors.
-/
theorem differentiated_reduced_load
    {m n : ℕ}
    (W : ℝ → Mat m n)
    (f g : ℝ → Vec n)
    (A : ℝ → Mat n n)
    (Wdot : Mat m n)
    (fdot gdot : Vec n)
    (Adot : Mat n n)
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

/-- Differentiate the reconstructed full-space vector u = g + V q. -/
theorem differentiated_reconstructed_state
    {m n : ℕ}
    (g : ℝ → Vec n)
    (V : ℝ → Mat n m)
    (q : ℝ → Vec m)
    (gdot : Vec n)
    (Vdot : Mat n m)
    (qdot : Vec m)
    (t₀ : ℝ)
    (hg : HasDerivAt g gdot t₀)
    (hV : HasDerivAt V Vdot t₀)
    (hq : HasDerivAt q qdot t₀) :
    HasDerivAt (fun t => g t + V t * q t)
      (gdot + Vdot * q t₀ + V t₀ * qdot) t₀ := by
  have hVq := hV.mul hq
  have hsum := hg.add hVq
  convert hsum using 1 <;> simp [add_assoc]

end MovingSpaceCAP
